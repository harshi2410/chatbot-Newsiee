from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from preprocess import MODEL_DIR, save_preprocessed


SPLITS_PATH = MODEL_DIR / "splits.pkl"


def train() -> Pipeline:
    if not SPLITS_PATH.exists():
        save_preprocessed()

    data = joblib.load(SPLITS_PATH)

    model = Pipeline(
        steps=[
            (
                "vectorizer",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    max_features=20000,
                    min_df=2,
                    sublinear_tf=True,
                ),
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    solver="liblinear",
                    random_state=42,
                ),
            ),
        ]
    )
    model.fit(data["X_train"], data["y_train"])

    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_DIR / "model.pkl")
    joblib.dump(model.named_steps["vectorizer"], MODEL_DIR / "vectorizer.pkl")
    print(f"Saved model to {MODEL_DIR / 'model.pkl'}")
    return model


if __name__ == "__main__":
    train()
