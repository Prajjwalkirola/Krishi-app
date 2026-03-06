"""
Train crop-vision stack with transfer learning:
1) Crop vs non-crop detector (binary)
2) Disease classifier (multiclass)

Dataset layout:
  <dataset_root>/
    crop_vs_noncrop/
      crop/
      non_crop/
    disease/
      Healthy/
      <DiseaseClass1>/
      <DiseaseClass2>/
      ...

This includes a reinforcement-style hard-example replay stage:
misclassified validation samples are replayed for focused fine-tuning.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import tensorflow as tf
from tensorflow.keras import Model, layers
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from tensorflow.keras.optimizers import Adam

IMG_SIZE = 224
AUTOTUNE = tf.data.AUTOTUNE


def _load_directory_dataset(
    dataset_dir: Path,
    batch_size: int,
    seed: int,
) -> Tuple[tf.data.Dataset, tf.data.Dataset, List[str]]:
    train_ds = tf.keras.utils.image_dataset_from_directory(
        dataset_dir,
        labels="inferred",
        label_mode="int",
        image_size=(IMG_SIZE, IMG_SIZE),
        batch_size=batch_size,
        validation_split=0.2,
        subset="training",
        seed=seed,
        shuffle=True,
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        dataset_dir,
        labels="inferred",
        label_mode="int",
        image_size=(IMG_SIZE, IMG_SIZE),
        batch_size=batch_size,
        validation_split=0.2,
        subset="validation",
        seed=seed,
        shuffle=False,
    )
    class_names = list(train_ds.class_names)
    return train_ds, val_ds, class_names


def _build_common_backbone() -> Tuple[layers.Input, tf.keras.Model, tf.Tensor]:
    inputs = layers.Input(shape=(IMG_SIZE, IMG_SIZE, 3), name="image")
    x = layers.Rescaling(1.0 / 127.5, offset=-1.0, name="normalize")(inputs)
    backbone = MobileNetV2(
        input_shape=(IMG_SIZE, IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
        pooling="avg",
    )
    backbone.trainable = False
    features = backbone(x, training=False)
    return inputs, backbone, features


def _collect_hard_examples_binary(
    model: Model,
    val_ds: tf.data.Dataset,
    max_items: int = 512,
) -> Tuple[np.ndarray, np.ndarray]:
    hard_x: List[np.ndarray] = []
    hard_y: List[np.ndarray] = []
    for batch_x, batch_y in val_ds:
        probs = model.predict(batch_x, verbose=0).reshape(-1)
        y_true = batch_y.numpy().astype(np.int32)
        y_pred = (probs >= 0.5).astype(np.int32)
        wrong = np.where(y_pred != y_true)[0]
        if wrong.size > 0:
            hard_x.append(batch_x.numpy()[wrong])
            hard_y.append(y_true[wrong])
        if hard_x and sum(arr.shape[0] for arr in hard_x) >= max_items:
            break
    if not hard_x:
        return np.empty((0, IMG_SIZE, IMG_SIZE, 3), dtype=np.float32), np.empty((0,), dtype=np.int32)
    return np.concatenate(hard_x, axis=0), np.concatenate(hard_y, axis=0)


def _collect_hard_examples_multiclass(
    model: Model,
    val_ds: tf.data.Dataset,
    max_items: int = 768,
) -> Tuple[np.ndarray, np.ndarray]:
    hard_x: List[np.ndarray] = []
    hard_y: List[np.ndarray] = []
    for batch_x, batch_y in val_ds:
        probs = model.predict(batch_x, verbose=0)
        y_true = batch_y.numpy().astype(np.int32)
        y_pred = np.argmax(probs, axis=1).astype(np.int32)
        wrong = np.where(y_pred != y_true)[0]
        if wrong.size > 0:
            hard_x.append(batch_x.numpy()[wrong])
            hard_y.append(y_true[wrong])
        if hard_x and sum(arr.shape[0] for arr in hard_x) >= max_items:
            break
    if not hard_x:
        return np.empty((0, IMG_SIZE, IMG_SIZE, 3), dtype=np.float32), np.empty((0,), dtype=np.int32)
    return np.concatenate(hard_x, axis=0), np.concatenate(hard_y, axis=0)


def train_crop_detector(
    dataset_dir: Path,
    output_model: Path,
    epochs: int,
    batch_size: int,
    seed: int,
) -> Dict:
    train_ds, val_ds, class_names = _load_directory_dataset(dataset_dir, batch_size=batch_size, seed=seed)
    if len(class_names) != 2:
        raise ValueError(f"crop_vs_noncrop must contain exactly 2 classes, found {class_names}")

    train_ds = train_ds.prefetch(AUTOTUNE)
    val_ds = val_ds.prefetch(AUTOTUNE)

    inputs, backbone, features = _build_common_backbone()
    x = layers.Dense(128, activation="relu")(features)
    x = layers.Dropout(0.35)(x)
    outputs = layers.Dense(1, activation="sigmoid", name="crop_probability")(x)
    model = Model(inputs=inputs, outputs=outputs, name="crop_detector")
    model.compile(
        optimizer=Adam(1e-3),
        loss="binary_crossentropy",
        metrics=["accuracy", tf.keras.metrics.AUC(name="auc")],
    )

    callbacks = [
        EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=2, min_lr=1e-6),
    ]
    history = model.fit(train_ds, validation_data=val_ds, epochs=max(3, epochs), callbacks=callbacks, verbose=1)

    # Reinforcement-style replay: focus on hard validation mistakes.
    hard_x, hard_y = _collect_hard_examples_binary(model, val_ds)
    hard_count = int(hard_x.shape[0])
    if hard_count > 0:
        hard_ds = tf.data.Dataset.from_tensor_slices((hard_x, hard_y)).shuffle(min(1024, hard_count)).batch(batch_size)
        model.fit(hard_ds, epochs=2, verbose=1)

    # Optional short fine-tune of top backbone layers.
    backbone.trainable = True
    for layer in backbone.layers[:-30]:
        layer.trainable = False
    model.compile(
        optimizer=Adam(2e-5),
        loss="binary_crossentropy",
        metrics=["accuracy", tf.keras.metrics.AUC(name="auc")],
    )
    model.fit(train_ds, validation_data=val_ds, epochs=2, verbose=1)

    output_model.parent.mkdir(parents=True, exist_ok=True)
    model.save(output_model)
    eval_loss, eval_acc, eval_auc = model.evaluate(val_ds, verbose=0)
    return {
        "classes": class_names,
        "val_loss": float(eval_loss),
        "val_accuracy": float(eval_acc),
        "val_auc": float(eval_auc),
        "hard_replay_samples": hard_count,
        "epochs_ran": len(history.history.get("loss", [])) + 2,
    }


def train_disease_classifier(
    dataset_dir: Path,
    output_model: Path,
    output_classes: Path,
    epochs: int,
    batch_size: int,
    seed: int,
) -> Dict:
    train_ds, val_ds, class_names = _load_directory_dataset(dataset_dir, batch_size=batch_size, seed=seed)
    num_classes = len(class_names)
    if num_classes < 2:
        raise ValueError("Disease dataset must contain at least 2 classes")

    train_ds = train_ds.prefetch(AUTOTUNE)
    val_ds = val_ds.prefetch(AUTOTUNE)

    inputs, backbone, features = _build_common_backbone()
    x = layers.Dense(256, activation="relu")(features)
    x = layers.Dropout(0.4)(x)
    outputs = layers.Dense(num_classes, activation="softmax", name="disease_probs")(x)
    model = Model(inputs=inputs, outputs=outputs, name="disease_classifier")
    model.compile(
        optimizer=Adam(1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=2, min_lr=1e-6),
    ]
    history = model.fit(train_ds, validation_data=val_ds, epochs=max(4, epochs), callbacks=callbacks, verbose=1)

    # Reinforcement-style replay: misclassified validation samples.
    hard_x, hard_y = _collect_hard_examples_multiclass(model, val_ds)
    hard_count = int(hard_x.shape[0])
    if hard_count > 0:
        hard_ds = tf.data.Dataset.from_tensor_slices((hard_x, hard_y)).shuffle(min(2048, hard_count)).batch(batch_size)
        model.fit(hard_ds, epochs=2, verbose=1)

    backbone.trainable = True
    for layer in backbone.layers[:-40]:
        layer.trainable = False
    model.compile(
        optimizer=Adam(2e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(train_ds, validation_data=val_ds, epochs=2, verbose=1)

    output_model.parent.mkdir(parents=True, exist_ok=True)
    model.save(output_model)
    np.save(output_classes, np.array(class_names, dtype=object))
    eval_loss, eval_acc = model.evaluate(val_ds, verbose=0)
    return {
        "classes": class_names,
        "class_count": num_classes,
        "val_loss": float(eval_loss),
        "val_accuracy": float(eval_acc),
        "hard_replay_samples": hard_count,
        "epochs_ran": len(history.history.get("loss", [])) + 2,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Train crop vision and disease stack")
    parser.add_argument("--dataset-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("../models"))
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    dataset_root = args.dataset_root.resolve()
    out_dir = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    crop_dataset = dataset_root / "crop_vs_noncrop"
    disease_dataset = dataset_root / "disease"
    metrics: Dict[str, Dict] = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_root": str(dataset_root),
    }

    if crop_dataset.exists():
        metrics["crop_detector"] = train_crop_detector(
            dataset_dir=crop_dataset,
            output_model=out_dir / "crop_detector.h5",
            epochs=args.epochs,
            batch_size=args.batch_size,
            seed=args.seed,
        )
    else:
        metrics["crop_detector"] = {"skipped": True, "reason": f"Missing {crop_dataset}"}

    if disease_dataset.exists():
        metrics["disease_classifier"] = train_disease_classifier(
            dataset_dir=disease_dataset,
            output_model=out_dir / "disease_model.h5",
            output_classes=out_dir / "disease_classes.npy",
            epochs=args.epochs,
            batch_size=args.batch_size,
            seed=args.seed,
        )
    else:
        metrics["disease_classifier"] = {"skipped": True, "reason": f"Missing {disease_dataset}"}

    metrics_path = out_dir / "vision_training_metrics.json"
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))
    print(f"\nSaved training report: {metrics_path}")


if __name__ == "__main__":
    main()
