from textblob import TextBlob
import re

def detect_emotion(text):
    """
    Extends generic Sentiment analysis to 4 specific Emotion classes:
    Happy, Angry, Disappointed, Neutral.
    """
    if not text:
        return "Neutral", 0.0
        
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    # Keyword modifiers
    text_lower = text.lower()
    angry_words = ['hate', 'horrible', 'worst', 'angry', 'scam', 'terrible', 'trash', 'garbage', 'furious']
    sad_words = ['disappointed', 'sad', 'crying', 'failed', 'broken', 'unhappy', 'let down', 'regret']
    
    angry_count = sum(1 for w in angry_words if re.search(r'\b' + w + r'\b', text_lower))
    sad_count = sum(1 for w in sad_words if re.search(r'\b' + w + r'\b', text_lower))
    
    # Base Confidence loosely mapped from polarity magnitude 
    confidence = min(100, abs(polarity) * 100 + 10)
    
    if angry_count > sad_count and polarity < 0:
        return "Angry", confidence + (angry_count * 5)
        
    elif sad_count >= angry_count and polarity < 0:
        return "Disappointed", confidence + (sad_count * 5)
        
    elif polarity > 0.2:
        return "Happy", confidence
        
    return "Neutral", max(10, confidence)
