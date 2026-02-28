import os
import os
import certifi
from datetime import datetime
from flask import Flask, render_template, request
from pymongo import MongoClient

app = Flask(__name__)

CATEGORIES = ["utilities", "entertainment", "school_fees", "shopping", "healthcare"]

def get_collection():
    uri = os.getenv("MONGO_URI")
    db_name = os.getenv("MONGO_DB", "survey_db")
    coll_name = os.getenv("MONGO_COLLECTION", "responses")
    if not uri:
        raise RuntimeError("MONGO_URI is not set. Run: set MONGO_URI=your_atlas_uri")
    client = MongoClient(uri, tls=True, tlsCAFile=certifi.where())
    return client[db_name][coll_name]

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/submit", methods=["POST"])
def submit():
    age = int(request.form["age"])
    gender = request.form["gender"]
    income = float(request.form["income"])

    expenses = {}
    total_expenses = 0.0
    for cat in CATEGORIES:
        checked = request.form.get(f"chk_{cat}")
        amt_str = request.form.get(f"amt_{cat}", "").strip()
        amt = float(amt_str) if (checked and amt_str) else 0.0
        expenses[cat] = amt
        total_expenses += amt

    doc = {
        "age": age,
        "gender": gender,
        "income": income,
        "expenses": expenses,
        "total_expenses": total_expenses,
        "created_at": datetime.utcnow(),
    }

    get_collection().insert_one(doc)
    return "Submission saved to MongoDB successfully!"

if __name__ == "__main__":
    app.run(debug=True)