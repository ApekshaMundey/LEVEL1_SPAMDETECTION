# Spam Detection System 🚫📩

An end-to-end **Spam Detection System** built using **Machine Learning**, featuring a **Flask backend**, **Streamlit frontend**, and **Analytics & Logging** to evaluate and monitor model performance.

The final deployed model is a **Balanced Linear SVM**, chosen after comparing multiple classifiers.

---

## 📁 Project Structure

```
LEVEL1_SPAMDETECTION/
│
├── backend/
│   ├── db_setup.py          # Database initialization
│   ├── flask_app.py         # Flask API for predictions & analytics logging
│   └── spam_logs.db         # SQLite database (ignored in GitHub)
│
├── frontend/
│   └── streamlit_app.py     # Streamlit UI (User + Admin views)
│
├── models/
│   ├── svm_spam_model.pkl   # Trained Balanced Linear SVM model
│   └── svm_vectorizer.pkl   # TF-IDF vectorizer
│
├── requirements.txt
├── README.md
├── .gitignore
```

---

## 🎯 Problem Statement

Spam messages reduce productivity and pose security risks.
This project classifies text messages as **Spam** or **Ham (Not Spam)** using machine learning, with **analytics to evaluate and monitor predictions**.

---

## 🤖 Machine Learning Model

* **Algorithm**: Balanced Linear Support Vector Machine (SVM)
* **Vectorization**: TF-IDF
* **Class Imbalance Handling**: `class_weight="balanced"`
* **Model Selection**: Based on evaluation metrics and confusion matrices

---

## 📊 Analytics & Evaluation

This project includes **model-level and system-level analytics**.

### 🔹 Model Evaluation Analytics

* Confusion Matrix
* Accuracy
* Precision
* Recall
* F1-score
* Comparison across multiple models
* Final model selected based on **balanced performance**

### 🔹 Prediction Analytics (Runtime)

* Total number of predictions
* Spam vs Ham distribution
* Timestamped prediction logs
* User-level and admin-level analytics
* Database-backed analytics using SQLite

### 🔹 Admin Analytics View

* View all prediction logs
* Track historical predictions
* Monitor model behavior over time

---

## 🛠️ Tech Stack

* **Language**: Python
* **Machine Learning**: Scikit-learn, NumPy, Pandas
* **Backend**: Flask (REST API)
* **Frontend**: Streamlit
* **Database**: SQLite
* **Model Persistence**: Pickle / Joblib

---

## ⚙️ System Architecture

1. User enters a message in the **Streamlit frontend**
2. Message is sent to the **Flask backend API**
3. Backend:

   * Vectorizes input text
   * Predicts Spam or Ham
   * Stores prediction, timestamp, and metadata in SQLite
4. Frontend:

   * Displays prediction to user
   * Shows analytics to admin

---

## 🚀 How to Run the Project

### 1️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 2️⃣ Run Backend (Flask API)

```bash
cd backend
python flask_app.py
```

Backend runs on:

```
http://127.0.0.1:5000
```

---

### 3️⃣ Run Frontend (Streamlit App)

Open a new terminal:

```bash
cd frontend
streamlit run streamlit_app.py
```

Streamlit UI opens in the browser.

---

## ✨ Key Features

* Text preprocessing & TF-IDF vectorization
* Multiple ML model comparison
* Best model selection using analytics
* Balanced Linear SVM for final prediction
* REST API with Flask
* Streamlit-based user interface
* Shows prediction as "Spam" or "Ham" with confidence
* Threshold setting using slider called "Spam sensitity"
* SQLite-based logging & analytics
* Admin dashboard for analytics
* Persistent ML models using `.pkl`

---

## 📁 Notes

* `spam_logs.db` is ignored from GitHub
* `.pkl` files are included for reproducibility
* Analytics are generated both **offline (evaluation)** and **online (runtime logging)**

---

## 📌 Future Enhancements

* Interactive analytics dashboard
* Graph-based analytics (Spam trends over time)
* User authentication
* Model retraining pipeline
* Cloud deployment
* Docker support

---

## 👩‍💻 Author

**Apeksha**
Machine Learning & Python Enthusiast
Portfolio Project

---

## ⭐ Project Status

✅ Completed
📊 Analytics Enabled
🚀 Open for Improvements
