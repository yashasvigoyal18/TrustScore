import pandas as pd
import os
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer

dataset = None
vectorizer = None
dataset_vectors = None

def load_dataset():
    global dataset, vectorizer, dataset_vectors
    if os.path.exists('models/dataset.pkl'):
        dataset = pd.read_pickle('models/dataset.pkl')
        
        # We need a separate vectorizer fitted purely to raw dataset text to compare apples-to-apples 
        # (or we could import the main one, but fitting one quickly here is safe for similarity)
        vectorizer = TfidfVectorizer(max_features=5000)
        
        # Fallback to empty if column is missing somehow
        if 'cleaned_review' in dataset.columns:
            dataset_vectors = vectorizer.fit_transform(dataset['cleaned_review'].fillna(''))
        else:
            dataset_vectors = vectorizer.fit_transform(dataset['review_text'].fillna(''))
            

def check_similarity(cleaned_text):
    """
    Returns max similarity score (0-100) and whether it's a duplicate (>85%).
    Requires the preprocessed text string.
    """
    global dataset, vectorizer, dataset_vectors
    
    if dataset is None:
        load_dataset()
        
    if dataset is None or vectorizer is None:
        # Failsafe if not generated
        return 0.0, False
        
    if not cleaned_text.strip():
        return 0.0, False
        
    input_vec = vectorizer.transform([cleaned_text])
    
    # Cosine Similarity between 1xN input and MxN dataset
    sim_scores = cosine_similarity(input_vec, dataset_vectors)
    
    max_sim = sim_scores.max() * 100
    
    # Cap float precision
    max_sim = round(max_sim, 2)
    is_duplicate = max_sim > 85.0
    
    return max_sim, is_duplicate
