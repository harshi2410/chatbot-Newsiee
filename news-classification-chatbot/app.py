from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Import lazily / defensively so the frontend still runs even before
# predict.py has a trained model wired up.
try:
    from predict import predict as predict_category
except Exception:
    predict_category = None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict_route():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()

    if not text:
        return jsonify({"error": "No text provided."}), 400
    if len(text) < 12:
        return jsonify({"error": "Please enter a longer headline or article excerpt."}), 400

    if predict_category is None:
        return jsonify({"error": "Model not available yet."}), 503

    try:
        result = predict_category(text)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        return jsonify({"error": "Model prediction failed."}), 500

    category = str(result.get("category", "other")).strip().lower()
    response = {
        "category": category,
        "confidence": float(result.get("confidence", 0.0)),
        "all_scores": result.get("all_scores", {}),
    }
    return jsonify(response)


MOCK_LATEST_NEWS = {
    "technology": [
        "Nvidia's new AI accelerator chip promises to slash data center power consumption by 40%.",
        "Cybersecurity experts warn of a new sophisticated zero-day vulnerability affecting millions of routers.",
        "Major software company announces a shift to fully decentralized cloud architecture next year."
    ],
    "sports": [
        "In a stunning upset, the underdogs took 6 wickets in just 10 balls to secure the T20 final.",
        "LeBron sets a new career milestone with a 40-point triple-double in last night's playoff game.",
        "Formula 1 announces two new street circuits for the upcoming season calendar."
    ],
    "politics": [
        "The Senate narrowly passes the sweeping new tax reform bill after a marathon 14-hour session.",
        "International delegates clash over carbon emission targets at the Geneva climate summit.",
        "Local mayoral race heats up as independent candidate gains unprecedented momentum in the polls."
    ],
    "entertainment": [
        "The much-anticipated fantasy epic shatters global box office records, earning $300M on opening weekend.",
        "Pop icon announces a surprise 50-city world tour starting this summer.",
        "Critically acclaimed indie film sweeps the major categories at this year's independent film awards."
    ],
    "business": [
        "Federal Reserve signals a potential interest rate cut next quarter amidst slowing inflation data.",
        "Tech giant acquires emerging AI startup for $4.2 billion in an all-cash deal.",
        "Global supply chain disruptions lead to unexpected quarterly losses for major retail chains."
    ],
    "world": [
        "UN peacekeepers deployed to the border region following escalating tensions between neighboring states.",
        "A 6.8 magnitude earthquake strikes off the coast, prompting brief tsunami warnings that were later canceled.",
        "Historic treaty signed in Vienna aims to regulate the use of autonomous drones in international airspace."
    ],
    "science": [
        "Astronomers capture the most detailed image yet of a supermassive black hole's accretion disk.",
        "Researchers develop a revolutionary biodegradable plastic alternative derived from algae.",
        "CRISPR gene-editing breakthrough paves the way for drought-resistant crops."
    ],
    "health": [
        "Alarming new statistics reveal 382 patients died this year of brainstroke in the metropolitan area alone.",
        "FDA approves a groundbreaking new targeted therapy for early-stage Alzheimer's disease.",
        "Recent study strongly links ultra-processed food consumption to increased risks of cardiovascular issues."
    ],
    "other": [
        "Local city council approves funding for a massive overhaul of the downtown public transit system.",
        "Annual food festival draws record crowds despite unexpected weekend rain showers.",
        "Community volunteers successfully plant 10,000 trees as part of the new urban greening initiative."
    ]
}

@app.route("/news", methods=["GET"])
def get_news():
    category = request.args.get("category", "other").lower()
    news_items = MOCK_LATEST_NEWS.get(category, MOCK_LATEST_NEWS["other"])
    return jsonify({"category": category, "news": news_items})

if __name__ == "__main__":
    app.run(debug=True)
