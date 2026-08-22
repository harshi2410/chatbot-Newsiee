from pathlib import Path

import json

import joblib
import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score, classification_report

from preprocess import MODEL_DIR, save_preprocessed
from train_model import train


def evaluate() -> None:
    splits_path = MODEL_DIR / "splits.pkl"
    model_path = MODEL_DIR / "model.pkl"

    if not splits_path.exists():
        save_preprocessed()
    if not model_path.exists():
        train()

    data = joblib.load(splits_path)
    model = joblib.load(model_path)

    with (MODEL_DIR / "label_map.json").open("r", encoding="utf-8") as f:
        raw_map = json.load(f)
    labels = [raw_map[str(i)] for i in range(len(raw_map))]

    y_pred = model.predict(data["X_test"])
    print(f"Accuracy: {accuracy_score(data['y_test'], y_pred):.4f}")
    print(classification_report(data["y_test"], y_pred, target_names=labels))

    fig, ax = plt.subplots(figsize=(9, 8))
    ConfusionMatrixDisplay.from_predictions(
        data["y_test"],
        y_pred,
        display_labels=labels,
        xticks_rotation=45,
        cmap="Blues",
        ax=ax,
        colorbar=False,
    )
    fig.tight_layout()
    out_path = MODEL_DIR / "confusion_matrix.png"
    fig.savefig(out_path, dpi=160)
    print(f"Saved confusion matrix to {out_path}")


if __name__ == "__main__":
    evaluate()
