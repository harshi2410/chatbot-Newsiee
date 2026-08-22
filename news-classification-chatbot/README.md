# NewsClassify AI

A Flask news classifier with a newsroom wire-dispatch frontend and a TF-IDF baseline model.

## Project Layout

- `dataset/news.csv` - training data with `text` and `category` columns.
- `preprocess.py` - cleans text, normalizes labels, creates a stratified split, and saves `model/label_map.json`.
- `train_model.py` - trains a TF-IDF + Logistic Regression classifier and saves `model/model.pkl`.
- `evaluate_model.py` - prints accuracy/classification metrics and saves `model/confusion_matrix.png`.
- `predict.py` - loads model artifacts once and exposes `predict(text)`.
- `app.py` - Flask app serving the UI and `/predict` API.

## Categories

Use these lowercase labels in `dataset/news.csv`:

`sports`, `politics`, `technology`, `entertainment`, `business`, `world`, `science`, `health`, `other`

Title case labels such as `Sports` also work because preprocessing normalizes them.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Train

Add data to `dataset/news.csv`:

```csv
text,category
"India wins the cricket final after a late surge",sports
"New chip startup raises funding for AI processors",technology
```

Then run:

```bash
python preprocess.py
python train_model.py
python evaluate_model.py
```

## Run

```bash
python app.py
```

Open `http://127.0.0.1:5000`.

The frontend has a lightweight keyword fallback, so it remains demoable even before model artifacts exist. Once `model/model.pkl` and `model/label_map.json` are present, `/predict` uses the trained classifier.
