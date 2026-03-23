import nltk
import re
import ssl

try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Ensure word corpus is loaded
try:
    nltk.data.find('corpora/words')
except LookupError:
    nltk.download('words')

# Load english dictionary
english_vocab = set(word.lower() for word in nltk.corpus.words.words())

def is_gibberish(text):
    """
    Returns True if the ratio of valid English words to total words is < 30%.
    Returns False otherwise.
    """
    if not text or not str(text).strip():
        return True, 0.0
        
    # Clean and tokenize
    text_cleaned = re.sub(r'[^a-zA-Z\s]', '', text.lower())
    words = text_cleaned.split()
    
    if not words:
        return True, 0.0
        
    valid_word_count = sum(1 for word in words if word in english_vocab)
    ratio = valid_word_count / len(words)
    
    # If less than 30% of words are actual dictionary words
    if ratio < 0.30:
        return True, ratio
    
    return False, ratio
