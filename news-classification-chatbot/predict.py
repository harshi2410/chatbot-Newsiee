import json
from pathlib import Path

import joblib
import numpy as np

from preprocess import clean_text


ROOT = Path(__file__).resolve().parent
MODEL_DIR = ROOT / "model"
MODEL_PATH = MODEL_DIR / "model.pkl"
LABEL_MAP_PATH = MODEL_DIR / "label_map.json"


def _load_artifacts():
    if not MODEL_PATH.exists() or not LABEL_MAP_PATH.exists():
        raise FileNotFoundError(
            "Model artifacts are missing. Run `python train_model.py` first."
        )
    model = joblib.load(MODEL_PATH)
    with LABEL_MAP_PATH.open("r", encoding="utf-8") as f:
        raw_label_map = json.load(f)
    label_map = {int(k): v for k, v in raw_label_map.items()}
    return model, label_map


try:
    MODEL, LABEL_MAP = _load_artifacts()
except Exception:
    MODEL, LABEL_MAP = None, None


def _softmax(scores):
    scores = np.asarray(scores, dtype=float)
    shifted = scores - np.max(scores)
    exp_scores = np.exp(shifted)
    return exp_scores / exp_scores.sum()


def _probabilities(model, text):
    if hasattr(model, "predict_proba"):
        return model.predict_proba([text])[0]
    if hasattr(model, "decision_function"):
        return _softmax(model.decision_function([text])[0])
    pred = model.predict([text])[0]
    probs = np.zeros(len(LABEL_MAP), dtype=float)
    probs[int(pred)] = 1.0
    return probs


def predict(text: str) -> dict:
    if MODEL is None or LABEL_MAP is None:
        raise RuntimeError("Model not loaded. Run `python train_model.py` first.")

    cleaned = clean_text(text)
    if not cleaned:
        raise ValueError("Text is empty after cleaning.")

    probs = _probabilities(MODEL, cleaned)
    best_idx = int(np.argmax(probs))
    all_scores = {
        LABEL_MAP[i]: round(float(probs[i]), 4)
        for i in range(len(probs))
    }
    return {
        "category": LABEL_MAP[best_idx],
        "confidence": round(float(probs[best_idx]), 4),
        "all_scores": all_scores,
    }
