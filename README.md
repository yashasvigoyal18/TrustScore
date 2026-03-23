# AI-Based Fake Review Detection System

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-lightgrey)
![Scikit-Learn](https://img.shields.io/badge/scikit--learn-Machine%20Learning-orange)

An advanced, comprehensive machine-learning web application designed to identify and filter out fake, malicious, or AI-generated product reviews. This system calculates a dynamic **TrustScore** for any given review by running the text and reviewer metadata through an extensive 10-module pipeline, combining Natural Language Processing (NLP), classical Machine Learning (ML), and behavioral analytics.

---

## Table of Contents

1. [System Overview & Abstract](#system-overview--abstract)
2. [Key Features & Capabilities](#key-features--capabilities)
3. [Architecture & Technology Stack](#architecture--technology-stack)
4. [Detailed Module Explanations](#detailed-module-explanations)
5. [TrustScore Calculation Mechanism](#trustscore-calculation-mechanism)
6. [Project Directory Structure](#project-directory-structure)
7. [Installation & Setup Details](#installation--setup-details)
8. [Usage Guide](#usage-guide)
9. [Chrome Extension Integration](#chrome-extension-integration)
10. [API Endpoint Documentation](#api-endpoint-documentation)

---

## System Overview & Abstract

With the rise of e-commerce, fake reviews have become a significant problem, artificially inflating product ratings or maliciously down-voting competitors. Furthermore, generative AI tools (like ChatGPT) have made creating hyper-realistic fake reviews easier than ever. 

This project tackles these issues by employing a multi-layered detection approach. It doesn't just look at whether the words sound "positive" or "negative"; it analyzes behavioral patterns, linguistic inconsistencies, network clusters (e.g., bot farms), and stylistic markers indicative of AI generation. All these factors culminate into an easy-to-understand **TrustScore (0-100)** to help users identify authentic reviews.

---

## Key Features & Capabilities

* **Multi-Model ML Pipeline**: A voting ensemble utilizing Logistic Regression, Naive Bayes, and Random Forest models trained on TF-IDF vectorized text to classify text intent.
* **AI-Generated Text Detection**: Heuristics to catch standard AI hallucination phrases or boilerplate generative text markers.
* **TrustScore Analytics Dashboard**: A comprehensive Flask frontend with built-in charts and cluster visualization utilizing live SQLite data.
* **Sentiment vs. Rating Verification**: Detects when a user leaves a "5-Star" rating but the text is explicitly negative (a common botting error).
* **Behavior & Network Tracking**: Cross-references reviewer IDs to catch rapid-fire review spam and coordinated clustering.
* **Multi-Language & Gibberish Safeguards**: Quickly eliminates non-linguistic spam and flags out-of-context foreign language reviews.

---

## Architecture & Technology Stack

The application is built as a monolithic web app with an interconnected browser extension.

### Backend Context
* **Core Framework**: `Flask` (Python)
* **API/Routing**: RESTful JSON endpoints via Flask routes (`/analyze_review`, `/dashboard_data`).
* **Database**: `SQLite3` handled via custom Python database wrapper (`database.py`).
* **CORS**: `flask-cors` handles cross-origin requests specifically for the Chrome extension injection.

### Machine Learning & NLP
* **scikit-learn**: Used for TF-IDF vectorization and deploying classification models.
* **NLTK (Natural Language Toolkit)**: Stopword removal, lemmatization, and tokenization.
* **TextBlob & langdetect**: Used for rapid sentiment polarity and language determination.

### Frontend Concept
* **Templates**: Jinja2 HTML templates (`templates/`) rendering Bootstrap-based UI.
* **Extension**: Vanilla JavaScript (`extension/popup.js`) communicating directly with the localhost Flask server.

---

## Detailed Module Explanations

The detection engine routes incoming reviews through the following discrete modules (orchestrated in `model.py`):

1. **Gibberish Detection (`gibberish_detector.py`)** 
   Scans character frequency and valid English word ratios. If a review is flagged as gibberish (e.g., "asdasdasd"), execution stops immediately, assigning a TrustScore of 5.
   
2. **Machine Learning Voting Ensemble (`train_model.py` / `model.py`)**
   The text is preprocessed (lowercased, punctuation stripped, stopwords removed, and lemmatized). It passes through `lr_model.pkl`, `nb_model.pkl`, and `rf_model.pkl`. The majority vote dictates the ML classification baseline. 

3. **Sentiment Analysis (`sentiment_analysis.py`)**
   Calculates a polarity score using TextBlob. It measures this against the numeric star rating. A highly negative text attached to a 5-star rating results in a harsh "Mismatch" penalty.

4. **Similarity / Duplicate Detection (`similarity_detector.py`)**
   Transforms the input into a TF-IDF vector and compares it via Cosine Similarity against a historical corpus (`models/dataset.pkl`). Automatically flags copy-pasted reviews.

5. **Behavior Analysis (`behavior_analysis.py`)**
   Queries the local database for historical reviews connected to the `reviewer_id`. Rapid consecutive postings or a history of purely 1-star/5-star extremes flags the account as suspicious.

6. **Pattern Detection (`pattern_detector.py`)**
   Regex-driven engine that spots excessive capitalization (shouting), too many exclamation points, or embedded spam URLs.

7. **AI Generation Detection (`ai_detector.py`)**
   Scans for structural formalities and phrasing unique to Large Language Models (e.g., "As an AI language model...", "In conclusion, it is worth noting...").

8. **Emotion & Language Detection (`emotion_detector.py` & `language_detector.py`)**
   Determines the core emotional undertone and ensures the review matches the expected language context.

9. **Network Cluster Detection (`network_detector.py`)**
   Checks relational data. If multiple user IDs are posting the same review on the same product at similar times, the entire cluster is flagged for coordinated bot activity.

---

## TrustScore Calculation Mechanism

The mathematical core of the engine relies on a baseline probability that gets iteratively penalized based on red flags.

* **Base Trust**: Extracted directly from the Logistic Regression probability of the "genuine" class (e.g., 85%).
* **Sentiment Mismatch Penalty**: `-20 points` (Text says bad, rating says good).
* **Duplicate Content Penalty**: `-40 points` (Plagiarized review).
* **High Suspicion Behavior Penalty**: `-20 points` (User history is toxic).
* **AI Probability Penalty**: `-30 points` (High likelihood of ChatGPT generation).
* **Suspicious Patterns Penalty**: `-5 points` per pattern (URLs, excessive ALL CAPS).
* **Network Clustering Penalty**: `-25 points` (Caught in a botnet).

*The final score is floored at 0 and capped at 100. A score below 50 automatically forces a "Fake Review" overall verdict.*

---

## Project Directory Structure

```text
final_project/
│
├── app.py                      # Main Flask web application server
├── model.py                    # Core aggregation pipeline for TrustScore
├── train_model.py              # Script to generate dataset & train ML models
├── database.py                 # SQLite database interaction layer
│
├── ai_detector.py              # V3 AI-text heuristics
├── behavior_analysis.py        # Reviewer history analytics
├── emotion_detector.py         # Psychological emotion text extraction
├── gibberish_detector.py       # Non-sense text blocker
├── language_detector.py        # Language isolation logic
├── network_detector.py         # Bot-farm and clustering detection
├── pattern_detector.py         # Regex pattern formatting issues
├── sentiment_analysis.py       # Polarity vs Rating consistency checks
├── similarity_detector.py      # TF-IDF Cosine Similarity engine
│
├── requirements.txt            # Python dependencies
├── README.md                   # Detailed Project Documentation
│
├── models/                     # Auto-generated by train_model.py
│   ├── dataset.pkl             # Reference dataset for duplicates
│   ├── lr_model.pkl            # Logistic Regression Model
│   ├── nb_model.pkl            # Naive Bayes Model
│   ├── rf_model.pkl            # Random Forest Model
│   └── vectorizer.pkl          # TF-IDF Transformer
│
├── extension/                  # Chrome Extension Source Code
│   ├── manifest.json
│   ├── popup.html
│   └── popup.js
│
├── static/                     # CSS, JS, Fonts for web UI
│   └── ...
└── templates/                  # Flask HTML views
    ├── index.html              # Testing sandbox
    ├── dashboard.html          # Global metrics dashboard
    ├── login.html              
    └── register.html           
```

---

## Installation & Setup Details

### 1. Prerequisites
Ensure you have Python 3.8+ installed on your operating system.

### 2. Environment Setup
It's highly recommended to use a virtual environment to keep dependencies isolated:
```bash
# Clone or navigate to the project directory
cd /path/to/final_project

# Initialize virtual environment
python3 -m venv venv

# Activate it
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

### 3. Dependency Installation
Install all required pip packages:
```bash
pip install -r requirements.txt
```

### 4. Model Training & Database Initialization
Before running the server, you **must** generate the ML models and populate the reference datasets. The script will also automatically download necessary NLTK corpora (like stopwords and wordnet).
```bash
python train_model.py
```
*Wait for the script to finish. It will print "Pipeline Complete! V3 artifacts generated." and the `models/` directory will be filled.*

---

## Usage Guide

1. **Start the Web Server**
   Ensure your virtual environment is activated and start Flask:
   ```bash
   python app.py
   ```
   The Flask development server will launch on port 5000: `http://127.0.0.1:5000`.

2. **Accessing the Web Portal**
   * Open your browser to `http://127.0.0.1:5000`. 
   * Navigate to `/register` to create a local administrator account.
   * Navigate to `/login` to access the protected sections.
   
3. **Using the Sandbox & Dashboard**
   * Use the **Home Interface** to paste in manual reviews, assign a rating, and test the pipeline's output. 
   * Use the **Dashboard Interface** to view aggregated database logs, see the real-time breakdown of fake vs genuine reviews, and observe network cluster graphs.

---

## Chrome Extension Integration

The project includes a browser extension allowing you to analyze reviews directly on supported e-commerce websites (or via a direct popup interface).

1. Open a Chromium-based browser (Google Chrome, Edge, Brave).
2. Type `chrome://extensions/` in the URL bar and press Enter.
3. Toggle the **Developer mode** switch (usually top right).
4. Click the **Load unpacked** button.
5. In the file dialog, select the `final_project/extension/` folder.
6. The extension will appear in your toolbar.
7. *Note: Ensure the local Flask server (`python app.py`) is running; the extension relies on localhost API requests to function.*

---

## API Endpoint Documentation

### `POST /analyze_review`
**Description**: Triggers the entire 10-module V3 pipeline on a provided text. Requires an active session (login).

**Request Form-Data/JSON Parameters**:
* `review_text` (String): The text content of the review.
* `rating` (Integer): The star rating (1-5).
* `reviewer_id` (String): Unique identifier of the user (used for behavioral tracking).

**Success Response (200 OK):**
```json
{
  "prediction": "Fake Review",
  "trust_score": 35,
  "sentiment": "Negative",
  "emotion": "Anger",
  "ai_generated_probability": 0,
  "language": "English",
  "similarity_score": 12,
  "reviewer_authenticity": 45,
  "suspicious_patterns": ["Excessive capitalization"],
  "ai_reasoning": [
    "Rating 5-Star does not match 'Negative' text sentiment",
    "Suspicious Reviewer History (Score: 45%)",
    "Excessive capitalization"
  ],
  "gibberish_detected": false,
  "voting": {
    "lr": "Fake",
    "nb": "Genuine",
    "rf": "Fake"
  }
}
```

### `GET /dashboard_data`
**Description**: Returns aggregate metrics for rendering charts on the Dashboard UI. Includes network clusters, trust distributions, and recent AI detection rates.

---
*Created as a comprehensive demonstration of Machine Learning integration within a modern web context.*
