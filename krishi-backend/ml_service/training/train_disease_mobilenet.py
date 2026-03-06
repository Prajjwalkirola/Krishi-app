"""
Disease Detection: MobileNetV2 + PlantVillage-style architecture.
Lightweight model for mobile/smartphone backend.
Download PlantVillage: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
Place in: training/data/PlantVillage/ with class subfolders.
"""
import os
import numpy as np

os.makedirs("../models", exist_ok=True)

IMG_SIZE = 224
NUM_CLASSES = 15  # Healthy + 14 disease classes (expandable to 38)
BATCH = 32
EPOCHS = 8

from tensorflow.keras import layers, Model
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.models import save_model

# Class names for PlantVillage-style (common diseases)
CLASS_NAMES = [
    "Healthy", "Bacterial_spot", "Early_blight", "Late_blight",
    "Leaf_Mold", "Septoria_leaf_spot", "Spider_mites", "Target_Spot",
    "Yellow_Leaf_Curl", "Mosaic_virus", "Powdery_mildew", "Rust",
    "Leaf_spot", "Blight", "Curl_virus",
]

# Check for PlantVillage data
DATA_DIRS = ["data/PlantVillage", "data/plant_village", "../data/PlantVillage"]
train_ds = val_ds = None

for DATA_DIR in DATA_DIRS:
    if os.path.exists(DATA_DIR):
        from tensorflow.keras.utils import image_dataset_from_directory
        train_ds = image_dataset_from_directory(
            DATA_DIR,
            image_size=(IMG_SIZE, IMG_SIZE),
            batch_size=BATCH,
            validation_split=0.2,
            subset="training",
            seed=42,
        )
        val_ds = image_dataset_from_directory(
            DATA_DIR,
            image_size=(IMG_SIZE, IMG_SIZE),
            batch_size=BATCH,
            validation_split=0.2,
            subset="validation",
            seed=42,
        )
        NUM_CLASSES = len(train_ds.class_names)
        print(f"Found {NUM_CLASSES} classes in {DATA_DIR}")
        break

# Build MobileNetV2 (lightweight for smartphones)
base = MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights="imagenet",
    pooling="avg",
)
base.trainable = False

x = layers.Dense(128, activation="relu")(base.output)
x = layers.Dropout(0.5)(x)
out = layers.Dense(NUM_CLASSES, activation="softmax")(x)

model = Model(inputs=base.input, outputs=out)
model.compile(
    optimizer=Adam(0.001),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)

if train_ds is not None:
    # MobileNetV2 expects [-1, 1]
    def preprocess(img, label):
        return (img / 127.5) - 1.0, label

    train_ds = train_ds.map(preprocess)
    val_ds = val_ds.map(preprocess)
    model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS)
else:
    print("No PlantVillage data. Training on synthetic data for demo.")
    X = np.random.randn(600, IMG_SIZE, IMG_SIZE, 3).astype(np.float32) * 0.3
    X = np.clip(X, -1, 1)
    y = np.random.randint(0, NUM_CLASSES, 600)
    model.fit(X, y, batch_size=BATCH, epochs=3)

# Save model + class names
save_model(model, "../models/disease_model.h5")
np.save("../models/disease_classes.npy", np.array(CLASS_NAMES[:NUM_CLASSES]))
print("✅ MobileNetV2 disease model saved to models/disease_model.h5")
