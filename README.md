# 🛡️ SentinelMail AI – NLP Spam & Phishing Detection System

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Framework-Flask%203.1-emerald.svg)](https://flask.palletsprojects.com/)
[![Scikit-Learn](https://img.shields.io/badge/ML-Scikit--Learn-orange.svg)](https://scikit-learn.org/)
[![NLP](https://img.shields.io/badge/NLP-NLTK%20%2B%20TF--IDF-purple.svg)](https://www.nltk.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**SentinelMail AI** is an intelligent, full-stack Natural Language Processing (NLP) web application designed to screen incoming emails, evaluate threat vectors, and detect spam or phishing attempts in real-time.

Built with a custom **Cyber Obsidian & Emerald Matrix** design system, SentinelMail AI combines classical machine learning (TF-IDF Vectorization + Naive Bayes Classifier) with interactive web telemetry and persistent scan history auditing.

---

## ✨ Features

- 🔬 **Real-Time NLP Email Scanner**: Evaluates sender metadata, subject lines, and email body content using text preprocessing, tokenization, stop-word removal, and TF-IDF vectorization.
- ⚡ **Neural Telemetry Checklist**: Interactive real-time pipeline visualizer showcasing NLP stages step-by-step.
- 🎯 **Confidence Meter & Risk Matrix**: Radial confidence percentage gauge with multi-tier threat risk categorization (`High`, `Medium`, `Low`).
- 🚩 **Keyword Threat Pill Detection**: Highlights suspicious urgency triggers, phishing hooks, and financial scam indicators.
- 📊 **Interactive Dashboard**: Live statistics showing Total Emails Scanned, Spam Detected, and Safe Emails with quick action cards.
- 💾 **SQLite Scan History Audit**: Persistent database storage with multi-column search filtering and record management.
- 🎨 **Futuristic UI/UX**: Built with Vanilla CSS, glassmorphism cards, responsive Bootstrap 5 grid, and custom Google Fonts (`Outfit` & `Plus Jakarta Sans`).
- 🧪 **Comprehensive Automated Test Suite**: Built-in 11 unit & integration test cases (`test_app.py`).

---

## 🛠️ Tech Stack & Architecture

- **Backend**: Python 3, Flask framework, SQLite3 database
- **Machine Learning & NLP**: `scikit-learn` (Multinomial Naive Bayes / TF-IDF Vectorizer), `nltk` (tokenization & stopwords filtering), `joblib`, `pandas`, `numpy`
- **Frontend**: HTML5, Vanilla CSS3 (Custom Design Tokens), JavaScript (Fetch API & DOM Manipulation), Bootstrap 5, FontAwesome 6

---

## 📁 Project Structure

```text
SPAM EMAIL DETECTION SYSTEM NLP/
├── app.py                   # Main Flask Application Server & Routes
├── test_app.py              # Automated 11-Test Suite
├── requirements.txt         # Python Package Dependencies
├── README.md                # Documentation & Getting Started Guide
├── models/
│   ├── model.pkl            # Trained Scikit-Learn Classifier Model
│   ├── vectorizer.pkl       # Fitted TF-IDF Vectorizer
│   ├── predict.py           # Inference Engine & Spam Keyword Analyzer
│   └── train_model.py       # Model Auto-Trainer Pipeline
├── dataset/
│   └── spam.csv             # Training Dataset (Ham & Spam SMS/Email Corpus)
├── utils/
│   └── preprocess.py        # Text Cleaning, Tokenization & NLTK Stopwords
├── database/
│   └── spam.db              # SQLite Database for Historical Scans
└── templates/
    ├── base.html            # Base Template & Floating Navigation
    ├── home.html            # Dashboard Analytics & Hero Section
    ├── scan.html            # Interactive NLP Scanner Console
    ├── history.html         # Scan History Data Table & Search
    ├── login.html           # System Access Authorization Portal
    └── about.html           # FAQ Database & Safety Recommendations
```

---

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.9 or higher
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/Hetansh564/SPAM-EMAIL-DETECTION.git
cd SPAM-EMAIL-DETECTION
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Pre-Download NLTK Corpora (Optional)
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

### 4. Run the Application
```bash
python app.py
```
Open your browser and navigate to: **`http://127.0.0.1:5000`**

---

## 🧪 Running Automated Tests

Run the full test suite to verify route authorization, login functionality, NLP pipeline execution, database operations, and search filtering:

```bash
python test_app.py
```

Expected Output:
```text
=========================================
RUNNING REVISED FLASK & NLP SYSTEM TESTS
=========================================
[+] Scan history database cleared for testing.
[PASS] Test 1: Login page loads successfully.
[PASS] Test 2: Unauthorized requests redirected to login page.
[PASS] Test 3: Dummy credentials accepted (Redirected to Home).
[PASS] Test 4: Open credentials accepted universally.
[PASS] Test 5: Dashboard loaded and verified 0 initial scans.
[PASS] Test 6: NLP pipeline processed spam email.
[PASS] Test 7: NLP pipeline processed safe email.
[PASS] Test 8: Dashboard statistics updated successfully.
[PASS] Test 9: Scan History page and SQL search filter works.
[PASS] Test 10: Row level deletion cleared database entry.
[PASS] Test 11: About documentation page validated.

=========================================
ALL 11 REVISED TESTS PASSED SUCCESSFULLY!
=========================================
```

---

## 📜 License

This project is open-source under the [MIT License](LICENSE).

---
*Created with ❤️ for Advanced NLP Email Security.*
