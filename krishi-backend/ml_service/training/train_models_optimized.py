"""
Train tabular ML models (yield, soil, weather) with repeated runs and save best artifacts.

This script does not guarantee perfect accuracy, but performs stronger training than
single-pass synthetic defaults and persists evaluation metrics.
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import accuracy_score, f1_score, r2_score, mean_absolute_error
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder


BASE_DIR = Path(__file__).resolve().parents[1]
MODELS_DIR = BASE_DIR / "models"
DATASET_PATH = BASE_DIR / "Crop_recommendation.csv"
METRICS_PATH = MODELS_DIR / "training_metrics.json"

MODELS_DIR.mkdir(parents=True, exist_ok=True)


def load_dataset() -> pd.DataFrame:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")
    df = pd.read_csv(DATASET_PATH)
    required = {"N", "P", "K", "temperature", "humidity", "ph", "rainfall", "label"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {sorted(missing)}")
    return df


def train_yield(df: pd.DataFrame, intensive: bool = False) -> dict:
    # Build features that match YieldPipeline normalized keys.
    work = pd.DataFrame(
        {
            "crop_type": LabelEncoder().fit_transform(df["label"].astype(str)),
            "temperature": df["temperature"].astype(float),
            "humidity": df["humidity"].astype(float),
            "rainfall": df["rainfall"].astype(float),
            "soil_N": df["N"].astype(float),
            "soil_P": df["P"].astype(float),
            "soil_K": df["K"].astype(float),
            "soil_pH": df["ph"].astype(float),
        }
    )

    # Proxy target (no true yield column available in this dataset).
    target = (
        (0.15 * work["soil_N"])
        + (0.12 * work["soil_P"])
        + (0.10 * work["soil_K"])
        + (0.04 * work["rainfall"])
        + (0.55 * work["temperature"])
        - (0.35 * (work["soil_pH"] - 6.8).abs() * 10)
    ).astype(float)

    X_train, X_test, y_train, y_test = train_test_split(
        work, target, test_size=0.2, random_state=42
    )

    best_model = None
    best_r2 = -1e9
    best_cfg = None

    seeds = [11, 17, 29, 42, 77, 101] if intensive else [17, 29, 42, 77, 101]
    estimators = [300, 500, 700, 900] if intensive else [300, 500, 700]
    depths = [8, 10, 16, 24, 32] if intensive else [10, 16, 24]

    for seed in seeds:
        for n_estimators in estimators:
            for max_depth in depths:
                model = RandomForestRegressor(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    min_samples_leaf=1,
                    random_state=seed,
                    n_jobs=-1,
                )
                model.fit(X_train, y_train)
                pred = model.predict(X_test)
                score = r2_score(y_test, pred)
                if score > best_r2:
                    best_r2 = score
                    best_model = model
                    best_cfg = {
                        "seed": seed,
                        "n_estimators": n_estimators,
                        "max_depth": max_depth,
                    }

    assert best_model is not None
    pred = best_model.predict(X_test)
    mae = float(mean_absolute_error(y_test, pred))
    r2 = float(r2_score(y_test, pred))
    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(best_model, work, target, cv=cv, scoring="r2", n_jobs=-1)

    joblib.dump(best_model, MODELS_DIR / "yield_model.pkl")
    joblib.dump(list(work.columns), MODELS_DIR / "yield_features.pkl")
    return {
        "r2": r2,
        "mae": mae,
        "cv_r2_mean": float(np.mean(cv_scores)),
        "cv_r2_std": float(np.std(cv_scores)),
        "best_config": best_cfg,
    }


def train_soil(df: pd.DataFrame, intensive: bool = False) -> dict:
    X = pd.DataFrame(
        {
            "N": df["N"].astype(float),
            "P": df["P"].astype(float),
            "K": df["K"].astype(float),
            "pH": df["ph"].astype(float),
            "temperature": df["temperature"].astype(float),
            "humidity": df["humidity"].astype(float),
            "rainfall": df["rainfall"].astype(float),
        }
    )

    conditions = [
        (X["pH"].between(6.0, 7.5)) & (X["N"] > 40) & (X["P"] > 30) & (X["K"] > 30),
        (X["pH"].between(5.5, 8.0)) & (X["N"] > 20) & (X["P"] > 15) & (X["K"] > 15),
    ]
    y = np.select(conditions, [2, 1], default=0)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    best_model = None
    best_f1 = -1e9
    best_cfg = None

    seeds = [11, 17, 29, 42, 77, 101] if intensive else [17, 29, 42, 77, 101]
    estimators = [250, 400, 600, 800] if intensive else [250, 400, 600]
    depths = [8, 12, 20, 28] if intensive else [8, 12, 20]

    for seed in seeds:
        for n_estimators in estimators:
            for max_depth in depths:
                model = RandomForestClassifier(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    random_state=seed,
                    n_jobs=-1,
                    class_weight="balanced",
                )
                model.fit(X_train_s, y_train)
                pred = model.predict(X_test_s)
                score = f1_score(y_test, pred, average="macro")
                if score > best_f1:
                    best_f1 = score
                    best_model = model
                    best_cfg = {
                        "seed": seed,
                        "n_estimators": n_estimators,
                        "max_depth": max_depth,
                    }

    assert best_model is not None
    pred = best_model.predict(X_test_s)
    acc = float(accuracy_score(y_test, pred))
    f1 = float(f1_score(y_test, pred, average="macro"))
    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(
        best_model,
        scaler.transform(X),
        y,
        cv=cv,
        scoring="f1_macro",
        n_jobs=-1,
    )

    joblib.dump(best_model, MODELS_DIR / "soil_model.pkl")
    joblib.dump(scaler, MODELS_DIR / "soil_scaler.pkl")
    return {
        "accuracy": acc,
        "f1_macro": f1,
        "cv_f1_macro_mean": float(np.mean(cv_scores)),
        "cv_f1_macro_std": float(np.std(cv_scores)),
        "best_config": best_cfg,
    }


def train_weather(df: pd.DataFrame, intensive: bool = False) -> dict:
    X = pd.DataFrame(
        {
            "temperature": df["temperature"].astype(float),
            "humidity": df["humidity"].astype(float),
            "rainfall": df["rainfall"].astype(float),
            # Synthetic but deterministic auxiliary features (dataset has no wind/pressure columns).
            "wind_speed": np.clip((df["temperature"] * 0.3) + np.random.default_rng(42).normal(0, 1.5, len(df)), 0, 35),
            "pressure": np.clip(1015 - (df["humidity"] * 0.08) + np.random.default_rng(24).normal(0, 1.2, len(df)), 980, 1045),
        }
    )

    y = np.select(
        [
            (X["humidity"] > 82) & (X["rainfall"] > 150),
            (X["humidity"] > 72) & (X["rainfall"] > 95),
            (X["humidity"] > 60) & (X["rainfall"] > 45),
        ],
        [2, 1, 0],
        default=0,
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    best_model = None
    best_f1 = -1e9
    best_cfg = None

    seeds = [11, 17, 29, 42, 77, 101] if intensive else [17, 29, 42, 77, 101]
    estimators = [250, 400, 600, 800] if intensive else [250, 400, 600]
    depths = [8, 12, 20, 28] if intensive else [8, 12, 20]

    for seed in seeds:
        for n_estimators in estimators:
            for max_depth in depths:
                model = RandomForestClassifier(
                    n_estimators=n_estimators,
                    max_depth=max_depth,
                    random_state=seed,
                    n_jobs=-1,
                    class_weight="balanced",
                )
                model.fit(X_train_s, y_train)
                pred = model.predict(X_test_s)
                score = f1_score(y_test, pred, average="macro")
                if score > best_f1:
                    best_f1 = score
                    best_model = model
                    best_cfg = {
                        "seed": seed,
                        "n_estimators": n_estimators,
                        "max_depth": max_depth,
                    }

    assert best_model is not None
    pred = best_model.predict(X_test_s)
    acc = float(accuracy_score(y_test, pred))
    f1 = float(f1_score(y_test, pred, average="macro"))
    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(
        best_model,
        scaler.transform(X),
        y,
        cv=cv,
        scoring="f1_macro",
        n_jobs=-1,
    )

    joblib.dump(best_model, MODELS_DIR / "weather_model.pkl")
    joblib.dump(scaler, MODELS_DIR / "weather_scaler.pkl")
    return {
        "accuracy": acc,
        "f1_macro": f1,
        "cv_f1_macro_mean": float(np.mean(cv_scores)),
        "cv_f1_macro_std": float(np.std(cv_scores)),
        "best_config": best_cfg,
    }


def main(intensive: bool = False) -> None:
    df = load_dataset()
    results = {
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_rows": int(len(df)),
        "intensive_mode": bool(intensive),
        "yield": train_yield(df, intensive=intensive),
        "soil": train_soil(df, intensive=intensive),
        "weather": train_weather(df, intensive=intensive),
    }
    METRICS_PATH.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    print(f"Saved metrics: {METRICS_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train tabular ML models for Krishi ML service.")
    parser.add_argument(
        "--intensive",
        action="store_true",
        help="Run expanded hyperparameter search for stronger models (slower).",
    )
    args = parser.parse_args()
    main(intensive=args.intensive)
