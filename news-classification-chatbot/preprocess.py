import argparse
import html
import json
import re
from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "dataset" / "news.csv"
MODEL_DIR = ROOT / "model"
VALID_LABELS = [
    "sports",
    "politics",
    "technology",
    "entertainment",
    "business",
    "world",
    "science",
    "health",
    "other",
]


def clean_text(text: str) -> str:
    text = html.unescape(str(text))
    text = text.lower()
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_category(category: str) -> str:
    value = str(category).strip().lower()
    aliases = {
        "sci/tech": "technology",
        "sci-tech": "technology",
        "tech": "technology",
        "entertainment & arts": "entertainment",
        "arts": "entertainment",
        "business and finance": "business",
        "finance": "business",
        "international": "world",
    }
    value = aliases.get(value, value)
    if value not in VALID_LABELS:
        raise ValueError(f"Unknown category '{category}'. Expected one of: {', '.join(VALID_LABELS)}")
    return value


def load_and_prepare(data_path: Path = DATA_PATH) -> pd.DataFrame:
    if not data_path.exists() or data_path.stat().st_size == 0:
        raise FileNotFoundError(
            f"{data_path} is missing or empty. Add a CSV with columns: text, category."
        )

    df = pd.read_csv(data_path)
    required = {"text", "category"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")

    df = df[["text", "category"]].dropna()
    df["text"] = df["text"].map(clean_text)
    df["category"] = df["category"].map(normalize_category)
    df = df[df["text"].str.len() > 0]
    df = df.drop_duplicates(subset=["text", "category"]).reset_index(drop=True)
    return df


def build_splits(df: pd.DataFrame, test_size: float, random_state: int):
    label_encoder = LabelEncoder()
    y = label_encoder.fit_transform(df["category"])
    X_train, X_test, y_train, y_test = train_test_split(
        df["text"],
        y,
        test_size=test_size,
        random_state=random_state,
    )
    return X_train, X_test, y_train, y_test, label_encoder


def save_preprocessed(test_size: float = 0.2, random_state: int = 42) -> None:
    MODEL_DIR.mkdir(exist_ok=True)
    df = load_and_prepare()
    X_train, X_test, y_train, y_test, label_encoder = build_splits(df, test_size, random_state)

    joblib.dump(
        {
            "X_train": X_train,
            "X_test": X_test,
            "y_train": y_train,
            "y_test": y_test,
        },
        MODEL_DIR / "splits.pkl",
    )

    label_map = {str(i): label for i, label in enumerate(label_encoder.classes_)}
    with (MODEL_DIR / "label_map.json").open("w", encoding="utf-8") as f:
        json.dump(label_map, f, indent=2)

    print(f"Prepared {len(df)} rows.")
    print(f"Train: {len(X_train)} | Test: {len(X_test)}")
    print(f"Labels: {', '.join(label_encoder.classes_)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean news.csv and save train/test splits.")
    parser.add_argument("--test-size", type=float, default=0.2)
    parser.add_argument("--random-state", type=int, default=42)
    args = parser.parse_args()
    save_preprocessed(args.test_size, args.random_state)


if __name__ == "__main__":
    main()
