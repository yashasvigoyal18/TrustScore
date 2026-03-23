import pickle
import os
from train_model import preprocess_text
from gibberish_detector import is_gibberish
from behavior_analysis import analyze_behavior
from similarity_detector import check_similarity
from sentiment_analysis import analyze_sentiment
from pattern_detector import detect_patterns

# V3 Modules
from ai_detector import detect_ai_generation
from emotion_detector import detect_emotion
from language_detector import detect_language
from network_detector import check_network_clusters
from database import log_review

# Globals to store the loaded models
lr_model = None
nb_model = None
rf_model = None
vectorizer = None

def load_models():
    """
    Loads the 3 trained models and vectorizer from disk.
    If they don't exist, it implies training hasn't occurred.
    """
    global lr_model, nb_model, rf_model, vectorizer
    if not os.path.exists('models/lr_model.pkl') or not os.path.exists('models/vectorizer.pkl'):
        return False
        
    with open('models/lr_model.pkl', 'rb') as f:
        lr_model = pickle.load(f)
    with open('models/nb_model.pkl', 'rb') as f:
        nb_model = pickle.load(f)
    with open('models/rf_model.pkl', 'rb') as f:
        rf_model = pickle.load(f)
        
    with open('models/vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
        
    return True


def predict_review(text, rating=None, reviewer_id=None):
    """
    Master pipeline routing text through all V3 AI modules.
    Returns the comprehensive Feature Object for the Dashboard.
    """
    if lr_model is None or vectorizer is None:
        if not load_models():
            raise Exception("Models not found. Please run train_model.py first.")
            
    # AI Reasoning accumulator
    ai_reasoning = []
    
    # 1. Gibberish Detection (Feature 1)
    gibberish, valid_ratio = is_gibberish(text)
    if gibberish:
        ai_reasoning.append(f"Meaningless or random characters detected (Valid English: {valid_ratio*100:.1f}%)")
        return {
            "prediction": "Invalid Review",
            "trust_score": 5,
            "sentiment": "Neutral",
            "emotion": "Neutral",
            "ai_generated_probability": 0,
            "language": "Unknown",
            "similarity_score": 0,
            "reviewer_authenticity": 0,
            "suspicious_patterns": ["Gibberish"],
            "ai_reasoning": ai_reasoning,
            "gibberish_detected": True,
            "voting": {
                "lr": "N/A", "nb": "N/A", "rf": "N/A"
            }
        }
        
    # 2. Text Preprocessing
    cleaned_text = preprocess_text(text)
    vectorized_text = vectorizer.transform([cleaned_text])
    
    # 3. Multi-Model Voting (Feature 8)
    lr_pred_idx = lr_model.predict(vectorized_text)[0]
    nb_pred_idx = nb_model.predict(vectorized_text)[0]
    rf_pred_idx = rf_model.predict(vectorized_text)[0]
    
    # Scikit-learn mostly returns string labels directly if we passed them
    lr_pred = lr_pred_idx if isinstance(lr_pred_idx, str) else lr_model.classes_[lr_pred_idx]
    nb_pred = nb_pred_idx if isinstance(nb_pred_idx, str) else nb_model.classes_[nb_pred_idx]
    rf_pred = rf_pred_idx if isinstance(rf_pred_idx, str) else rf_model.classes_[rf_pred_idx]
    
    votes = [lr_pred, nb_pred, rf_pred]
    fake_votes = sum(1 for v in votes if v == 'fake')
    genuine_votes = sum(1 for v in votes if v == 'genuine')
    
    ml_prediction = "fake" if fake_votes > genuine_votes else "genuine"
    
    # Calculate base TrustScore from probabilities
    lr_prob = lr_model.predict_proba(vectorized_text)[0]
    genuine_idx = list(lr_model.classes_).index('genuine') if 'genuine' in lr_model.classes_ else -1
    
    base_trust = 0
    if genuine_idx != -1:
        base_trust = lr_prob[genuine_idx] * 100
    else:
        # Failsafe
        base_trust = 85 if ml_prediction == 'genuine' else 15

    if ml_prediction == 'fake':
        ai_reasoning.append(f"AI Models detected synthetic language (Voting: {fake_votes}/3 Fake)")
        
    # 4. Sentiment Analysis (Feature 5)
    sentiment, mismatch = analyze_sentiment(text, rating)
    if mismatch:
        ai_reasoning.append(f"Rating {rating}-Star does not match '{sentiment}' text sentiment")
        
    # 5. Similarity Detection (Feature 3)
    sim_score, is_duplicate = check_similarity(cleaned_text)
    if is_duplicate:
        ai_reasoning.append(f"Duplicate content found (Similarity: {sim_score}%)")
        
    # 6. Behavior Analysis (Feature 2)
    auth_score, suspicion_level, behavior_metrics = analyze_behavior(reviewer_id)
    if suspicion_level in ["High", "Medium"]:
        ai_reasoning.append(f"Suspicious Reviewer History (Score: {auth_score}%)")
        
    # 7. Pattern Detection (Feature 6)
    suspicious_patterns = detect_patterns(text)
    for p in suspicious_patterns:
        ai_reasoning.append(p)

    # --- V3 NEW MODULES ---

    # 8. AI Generated Review Detection (V3 Feature 1)
    ai_gen_prob, ai_gen_reason = detect_ai_generation(text)
    if ai_gen_prob > 50:
        ai_reasoning.append(ai_gen_reason)

    # 9. Emotion Detection (V3 Feature 2)
    emotion, emotion_conf = detect_emotion(text)

    # 10. Language Detection (V3 Feature 4)
    language, lang_conf = detect_language(text)
    if language != "English" and language != "Unknown":
        ai_reasoning.append(f"Mixed or Non-English language detected: {language}")

    # 11. Fake Review Network Detection (V3 Feature 3)
    is_network_suspicious, network_reasons = check_network_clusters(reviewer_id)
    for nr in network_reasons:
        ai_reasoning.append(nr)
        
    # 8. Final TrustScore Calculation
    final_trust = base_trust
    
    if mismatch: final_trust -= 20
    if is_duplicate: final_trust -= 40
    if suspicion_level == "High": final_trust -= 20
    if suspicious_patterns: final_trust -= (len(suspicious_patterns) * 5)
    if ai_gen_prob > 70: final_trust -= 30
    if is_network_suspicious: final_trust -= 25
    
    # Floor/Ceil constraints
    final_trust = max(0, min(100, int(final_trust)))
    
    # Final String Label (If it was genuine but penalized heavily, flip it)
    final_prediction = "Genuine Review"
    if ml_prediction == 'fake' or final_trust < 50:
        final_prediction = "Fake Review"
    
    if len(ai_reasoning) == 0:
        ai_reasoning.append("Review appears organic and natural.")

    # 12. Database Logging (V3 Requirement)
    log_review(reviewer_id, text, rating, 1 if final_prediction == "Fake Review" else 0, emotion, language)

    # Feature Object Output
    return {
        "prediction": final_prediction,
        "trust_score": final_trust,
        "sentiment": sentiment,
        "emotion": emotion,
        "ai_generated_probability": ai_gen_prob,
        "language": language,
        "similarity_score": sim_score,
        "reviewer_authenticity": auth_score,
        "suspicious_patterns": suspicious_patterns,
        "ai_reasoning": ai_reasoning,
        "gibberish_detected": False,
        "voting": {
            "lr": "Fake" if lr_pred == "fake" else "Genuine",
            "nb": "Fake" if nb_pred == "fake" else "Genuine",
            "rf": "Fake" if rf_pred == "fake" else "Genuine"
        }
    }
