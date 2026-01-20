from flask import Flask, request, jsonify
import pickle
import sqlite3
import nltk
import re
import numpy as np
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from collections import defaultdict
import os

# ---------------- PATHS ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "..", "models")
DB_PATH = r"C:\Users\ADMIN\Level1_SpamDetection\backend\spam_logs.db"

# ---------------- ADMIN ----------------
ADMIN_KEY = "admin123"
def admin_required(fn):
    def wrapper(*args, **kwargs):
        key = request.headers.get("X-Admin-Key")
        if key != ADMIN_KEY:
            return jsonify({"error": "Unauthorized"}), 401
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper

# ---------------- NLP ----------------
nltk.download("stopwords")
ps = PorterStemmer()
stop_words = set(stopwords.words("english"))
def preprocess_text(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\d+", "", text)
    words = text.split()
    words = [ps.stem(w) for w in words if w not in stop_words]
    return " ".join(words)

# ---------------- LOAD MODEL ----------------
with open(os.path.join(MODEL_DIR, "svm_spam_model.pkl"), "rb") as f:
    model = pickle.load(f)
with open(os.path.join(MODEL_DIR, "svm_vectorizer.pkl"), "rb") as f:
    vectorizer = pickle.load(f)

# ---------------- APP ----------------
app = Flask(__name__)
@app.route("/")
def home():
    return "Spam Detection API is running"

# ---------------- PREDICT ----------------
@app.route("/predict", methods=["POST"])
def predict():
    data = request.get_json()
    message = data["message"]
    user_id = data.get("user_id", "anonymous")
    threshold = float(data.get("threshold", 0.5))
    clean_msg = preprocess_text(message)
    X = vectorizer.transform([clean_msg])
    decision_score = model.decision_function(X)[0]
    confidence = 1 / (1 + np.exp(-decision_score))
    prediction = "spam" if confidence >= threshold else "ham"
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO prediction_logs (user_id, message, prediction, confidence)
        VALUES (?, ?, ?, ?)
    """, (user_id, message, prediction, confidence))
    conn.commit()
    conn.close()
    return jsonify({
        "prediction": prediction,
        "confidence": round(confidence, 3)
    })

# ---------------- USER LOGS ----------------
@app.route("/logs/<user_id>", methods=["GET"])
def get_logs(user_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, message, prediction, confidence, timestamp
        FROM prediction_logs
        WHERE user_id = ?
        ORDER BY timestamp DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return jsonify([
        {
            "id": r[0],
            "message": r[1],
            "prediction": r[2],
            "confidence": r[3],
            "timestamp": r[4]
        } for r in rows
    ])

# ---------------- USER ANALYTICS ----------------
@app.route("/analytics/<user_id>", methods=["GET"])
def analytics(user_id):
    start_time = request.args.get("start_time")
    end_time = request.args.get("end_time")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if start_time and end_time:
        cursor.execute("""
            SELECT prediction, confidence, timestamp
            FROM prediction_logs
            WHERE user_id = ?
            AND timestamp BETWEEN ? AND ?
        """, (user_id, start_time, end_time))
    else:
        cursor.execute("""
            SELECT prediction, confidence, timestamp
            FROM prediction_logs
            WHERE user_id = ?
        """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    spam_ham = defaultdict(int)
    confidences = []
    time_series = defaultdict(int)
    for prediction, confidence, timestamp in rows:
        spam_ham[prediction] += 1
        confidences.append(confidence)
        time_series[timestamp[:10]] += 1
    return jsonify({
        "spam_ham": dict(spam_ham),
        "confidences": confidences,
        "time_series": dict(time_series)
    })

# ---------------- ADMIN LOGS ----------------
@app.route("/admin/logs", methods=["GET"])
@admin_required
def admin_logs():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, user_id, message, prediction, timestamp
        FROM prediction_logs
        ORDER BY timestamp DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return jsonify([
        {
            "prediction_id": r[0],
            "user_id": r[1],
            "message": r[2],
            "prediction": r[3],
            "timestamp": r[4]
        } for r in rows
    ])

# ---------------- ADMIN ANALYTICS ----------------
@app.route("/admin/analytics", methods=["GET"])
@admin_required
def admin_analytics():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT prediction, COUNT(*)
        FROM prediction_logs
        GROUP BY prediction
    """)
    spam_ham = cursor.fetchall()
    cursor.execute("""
        SELECT confidence FROM prediction_logs
    """)
    confidences = [r[0] for r in cursor.fetchall()]
    cursor.execute("""
        SELECT DATE(timestamp), COUNT(*)
        FROM prediction_logs
        GROUP BY DATE(timestamp)
        ORDER BY DATE(timestamp)
    """)
    time_trend = cursor.fetchall()
    conn.close()
    return jsonify({
        "spam_ham": spam_ham,
        "confidences": confidences,
        "time_trend": time_trend
    })

if __name__ == "__main__":
    app.run(debug=True)
