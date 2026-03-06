import pickle
from pathlib import Path


MODELS_DIR = Path(__file__).resolve().parents[1] / "models"


class _FallbackModel:
    def __init__(self, default_value: float):
        self.default_value = default_value

    def predict(self, X):
        return [self.default_value]


def _load_pickle_model(filename: str, fallback: float):
    model_path = MODELS_DIR / filename
    try:
        with model_path.open("rb") as f:
            return pickle.load(f)
    except Exception:
        return _FallbackModel(fallback)


soil_model = _load_pickle_model("soil_model.pkl", 0.5)
yield_model = _load_pickle_model("yield_model.pkl", 2.0)
