from textblob import TextBlob

def analyze_sentiment(text, rating=None):
    """
    Returns Sentiment (Positive/Neutral/Negative) using TextBlob.
    Also validates mismatch between Rating (1-5) and Sentiment.
    """
    if not text:
        return "Neutral", False
        
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    
    sentiment = "Neutral"
    if polarity > 0.1:
        sentiment = "Positive"
    elif polarity < -0.1:
        sentiment = "Negative"
        
    mismatch = False
    
    if rating:
        rating_val = int(rating)
        # 5 star but negative text
        if rating_val >= 4 and sentiment == "Negative":
            mismatch = True
        # 1-2 star but positive text
        elif rating_val <= 2 and sentiment == "Positive":
            mismatch = True
            
    return sentiment, mismatch
