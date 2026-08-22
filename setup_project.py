import os

# Main project folder
project_name = "news-classification-chatbot"

# Folders to create
folders = [
    "dataset",
    "model",
    "templates",
    "static"
]

# Files to create
files = [
    "app.py",
    "train_model.py",
    "predict.py",
    "preprocess.py",
    "evaluate_model.py",
    "requirements.txt",
    "README.md",
    "dataset/news.csv",
    "templates/index.html",
    "static/style.css",
    "static/script.js"
]

# Create main project folder
os.makedirs(project_name, exist_ok=True)

# Create folders
for folder in folders:
    os.makedirs(os.path.join(project_name, folder), exist_ok=True)

# Create files
for file in files:
    filepath = os.path.join(project_name, file)

    # Create file only if it doesn't already exist
    if not os.path.exists(filepath):
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("")

print("✅ News Classification Chatbot project created successfully!")
print(f"📁 Project location: {os.path.abspath(project_name)}")