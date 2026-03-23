import re
from collections import Counter

def detect_patterns(text):
    """
    Checks the text against predefined suspicious behaviors.
    Returns a list of reasons/patterns found.
    """
    patterns = []
    if not text:
        return patterns
        
    # Check 1: Excessive punctuation (3 or more exclamation/question marks)
    if re.search(r'[!?]{3,}', text):
        patterns.append("Excessive punctuation detected")
        
    # Check 2: Extremely short review
    words = text.split()
    if len(words) < 5:
        patterns.append("Extremely short review length")
        
    # Check 3: ALL CAPS screaming
    # If more than 50% of alphabetic characters are uppercase
    alpha_chars = re.sub(r'[^a-zA-Z]', '', text)
    if len(alpha_chars) > 5:
        upper_chars = sum(1 for c in alpha_chars if c.isupper())
        if (upper_chars / len(alpha_chars)) > 0.5:
            patterns.append("Excessive capitalization (SHOUTING)")
            
    # Check 4: Repeated Keywords
    # Count word frequencies ignoring case
    word_counts = Counter(word.lower() for word in words if len(word) > 3)
    repeated_words = [word for word, count in word_counts.items() if count >= 3]
    if repeated_words:
        patterns.append(f"Repeated keywords ({', '.join(repeated_words)})")
        
    # Check 5: Overly promotional adjectives
    promotional_words = {'amazing', 'perfect', 'incredible', 'best', 'wonderful', 'flawless', 'miracle', 'guaranteed'}
    found_promo = [word.lower() for word in words if word.lower() in promotional_words]
    
    if len(found_promo) >= 3:
        patterns.append("Overly promotional language")
        
    return patterns
