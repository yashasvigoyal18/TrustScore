import pandas as pd
import numpy as np
import pickle
import re
import nltk
import os
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# Download required NLTK corpuses
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')

lemmatizer = WordNetLemmatizer()
stop_words = set(stopwords.words('english'))

def preprocess_text(text):
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'[^a-z\s]', '', text)
    words = text.split()
    cleaned_words = [lemmatizer.lemmatize(word) for word in words if word not in stop_words]
    return " ".join(cleaned_words)


def create_synthetic_dataset():
    data = [
        # --- GENUINE ---
        {"review_text": "This product is amazing and works perfectly. Highly recommended!", "label": "genuine"},
        {"review_text": "Great quality and fast shipping. Overall I am very satisfied with this purchase.", "label": "genuine"},
        {"review_text": "Good value for money. It does exactly what it is supposed to do.", "label": "genuine"},
        {"review_text": "I've been using this for a month now and I absolutely love it.", "label": "genuine"},
        {"review_text": "Solid build, nice design, works properly. Five stars.", "label": "genuine"},
        {"review_text": "The battery life could be better, but the screen is fantastic.", "label": "genuine"},
        {"review_text": "I bought this blender last week and it is absolutely phenomenal. It crushes ice with ease and the build quality feels very premium.", "label": "genuine"},
        {"review_text": "Very happy with the results so far, been using it daily.", "label": "genuine"},
        {"review_text": "A bit expensive but worth every penny for the reliability.", "label": "genuine"},
        
        # --- FAKE / SPAM ---
        {"review_text": "BUY THIS NOW SO AMAZING MAKE MONEY AT HOME FAST!!!", "label": "fake"},
        {"review_text": "Horrible garbage do not buy the seller is a scammer took my money!!", "label": "fake"},
        {"review_text": "Great Great Great Great Great Great Great Great", "label": "fake"},
        {"review_text": "I hate this. Worst thing ever. Disgusting. Ruined my life.", "label": "fake"},
        {"review_text": "Click here for free iphones http://scam.com", "label": "fake"},
        {"review_text": "asdfasdfasdfasdf zcxvzvcc", "label": "fake"},
        {"review_text": "This pill helped me lose 500 pounds in one day magic!", "label": "fake"},
        {"review_text": "Best amazing best perfect top incredible wonderful amazing amazing", "label": "fake"},
        {"review_text": "Wow so nice wow wow wow I love it so much wow", "label": "fake"},
        
        # --- AI GENERATED STYLE (FAKE) ---
        {"review_text": "As an AI language model, it is important to note that this product offers a superior experience. Furthermore, the design is highly efficient. In conclusion, it is worth noting the quality is high.", "label": "fake"},
        {"review_text": "Additionally, it is crucial to remember that this item provides a diverse range of features. In summary, the product is a testament to modern engineering.", "label": "fake"},
        {"review_text": "Delve into the tapestry of excellence with this specific acquisition. It is worth noting that the efficiency is unparalleled.", "label": "fake"},
        
        # --- EMOTIONAL EXTREMES (MIXED LABELS) ---
        {"review_text": "I AM SO ANGRY THIS IS A SCAM DO NOT BUY GARBARGE TRASH!!", "label": "fake"},
        {"review_text": "I am deeply disappointed with the failure of this device. It broke on day one.", "label": "genuine"},
        {"review_text": "I am so happy and thrilled with this purchase! Best day ever!", "label": "genuine"},
        {"review_text": "This is the worst experience of my life, I want a refund now.", "label": "genuine"}
    ]
    df = pd.DataFrame(data * 30)  # Multiplied for better training
    return df

def train_and_export():
    print("Loading V3 Synthetic Dataset...")
    df = create_synthetic_dataset()
    
    # Export raw dataset for similarity checks
    os.makedirs('models', exist_ok=True)
    df.to_pickle('models/dataset.pkl')
    
    print("Preprocessing text data...")
    df['cleaned_review'] = df['review_text'].apply(preprocess_text)
    
    X = df['cleaned_review']
    y = df['label']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Extracting features using TF-IDF...")
    vectorizer = TfidfVectorizer(max_features=5000)
    X_train_tfidf = vectorizer.fit_transform(X_train)
    X_test_tfidf = vectorizer.transform(X_test)
    
    print("Training Logistic Regression...")
    lr_model = LogisticRegression()
    lr_model.fit(X_train_tfidf, y_train)
    print("LR Accuracy:", accuracy_score(y_test, lr_model.predict(X_test_tfidf)))
    
    print("Training Naive Bayes...")
    nb_model = MultinomialNB()
    nb_model.fit(X_train_tfidf, y_train)
    print("NB Accuracy:", accuracy_score(y_test, nb_model.predict(X_test_tfidf)))
    
    print("Training Random Forest...")
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_model.fit(X_train_tfidf, y_train)
    print("RF Accuracy:", accuracy_score(y_test, rf_model.predict(X_test_tfidf)))
    
    print("Saving 3 models and vectorizer to /models...")
    with open('models/lr_model.pkl', 'wb') as f:
        pickle.dump(lr_model, f)
    with open('models/nb_model.pkl', 'wb') as f:
        pickle.dump(nb_model, f)
    with open('models/rf_model.pkl', 'wb') as f:
        pickle.dump(rf_model, f)
    with open('models/vectorizer.pkl', 'wb') as f:
        pickle.dump(vectorizer, f)
        
    print("Pipeline Complete! V3 artifacts generated.")

if __name__ == "__main__":
    train_and_export()
