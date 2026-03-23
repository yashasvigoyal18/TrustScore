import sqlite3
import os
import datetime

DB_PATH = 'trustscore.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Create the reviews tracking table with V3 columns
    c.execute('''
        CREATE TABLE IF NOT EXISTS reviews_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reviewer_id TEXT,
            review_text TEXT,
            rating INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_fake_prediction BOOLEAN,
            emotion TEXT,
            language TEXT
        )
    ''')
    
    # Check if columns exist (for migration if db already exists)
    c.execute("PRAGMA table_info(reviews_log)")
    columns = [col[1] for col in c.fetchall()]
    if 'emotion' not in columns:
        c.execute('ALTER TABLE reviews_log ADD COLUMN emotion TEXT DEFAULT "Neutral"')
    if 'language' not in columns:
        c.execute('ALTER TABLE reviews_log ADD COLUMN language TEXT DEFAULT "English"')
    
    # Store network clusters
    c.execute('''
        CREATE TABLE IF NOT EXISTS flagged_clusters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reviewer_id TEXT,
            cluster_reason TEXT,
            flagged_on DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create User Authentication Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def log_review(reviewer_id, review_text, rating, prediction_is_fake, emotion="Neutral", language="English"):
    """
    Inserts a new review record into the DB.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO reviews_log (reviewer_id, review_text, rating, is_fake_prediction, emotion, language)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (reviewer_id, review_text, rating, prediction_is_fake, emotion, language))
    
    conn.commit()
    conn.close()

def get_user_stats(reviewer_id):
    """
    Counts total user reviews and how many in the last 24 hours.
    Returns: (total_reviews, reviews_last_24h)
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Total
    c.execute('SELECT COUNT(*) FROM reviews_log WHERE reviewer_id = ?', (reviewer_id,))
    total = c.fetchone()[0]
    
    # Last 24 Hours
    yesterday_str = (datetime.datetime.now() - datetime.timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S')
    c.execute('''
        SELECT COUNT(*) FROM reviews_log 
        WHERE reviewer_id = ? AND timestamp >= ?
    ''', (reviewer_id, yesterday_str))
    
    last_24h = c.fetchone()[0]
    
    conn.close()
    return total, last_24h

def log_cluster_flag(reviewer_id, reason):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO flagged_clusters (reviewer_id, cluster_reason)
        VALUES (?, ?)
    ''', (reviewer_id, reason))
    conn.commit()
    conn.close()

def get_network_cluster_data():
    """
    Returns array of cluster dicts linking reviewer_id -> counts for Dashboard Chart.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''
        SELECT reviewer_id, COUNT(*) as spam_count 
        FROM flagged_clusters 
        GROUP BY reviewer_id 
        ORDER BY spam_count DESC LIMIT 10
    ''')
    results = c.fetchall()
    conn.close()
    
    return [{"reviewer_id": str(r[0]), "flags": int(r[1])} for r in results]

def get_dashboard_stats():
    """
    Returns aggregated stats for the dashboard charts.
    """
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Fake vs Genuine (Handle NULL by counting as fake/genuine)
    c.execute('SELECT COALESCE(is_fake_prediction, 0), COUNT(*) FROM reviews_log GROUP BY is_fake_prediction')
    rows = c.fetchall()
    prediction_stats = {"fake": 0, "genuine": 0}
    for row in rows:
        if row[0]: prediction_stats["fake"] = int(row[1])
        else: prediction_stats["genuine"] = int(row[1])
        
    # Emotion Distribution (Handle NULL with COALESCE)
    c.execute('SELECT COALESCE(emotion, "Neutral"), COUNT(*) FROM reviews_log GROUP BY emotion')
    rows = c.fetchall()
    # Pre-fill common emotions
    emotion_stats = {"Happy": 0, "Angry": 0, "Disappointed": 0, "Neutral": 0}
    for row in rows:
        emotion_stats[str(row[0])] = int(row[1])
    
    # Language Distribution
    c.execute('SELECT COALESCE(language, "English"), COUNT(*) FROM reviews_log GROUP BY language')
    rows = c.fetchall()
    language_stats = {}
    for row in rows:
        language_stats[str(row[0])] = int(row[1])
    
    conn.close()
    
    return {
        "predictions": prediction_stats,
        "emotions": emotion_stats,
        "languages": language_stats
    }

def create_user(username, password_hash):
    """Registers a new user in the DB returns True if success, False if exists."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, password_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user_by_username(username):
    """Returns user dict if exists, else None."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id, username, password_hash FROM users WHERE username = ?', (username,))
    row = c.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "username": row[1], "password_hash": row[2]}
    return None

# Auto-initialize on import
init_db()
