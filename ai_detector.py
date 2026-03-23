import re

def detect_ai_generation(text):
    """
    Simulates AI content detection (like an LLM Watermark detector).
    Returns a probability (0-100%) and a reason context string.
    """
    if not text:
        return 0, "No text provided."
        
    ai_phrases = [
        r"as an ai language model",
        r"it is important to note",
        r"it is worth noting",
        r"in conclusion",
        r"delve into",
        r"tapestry of",
        r"testament to",
        r"additionally",
        r"furthermore",
        r"in summary",
        r"crucial to remember",
        r"shed light on"
    ]
    
    score = 5 # Baseline
    found_phrases = []
    
    text_lower = text.lower()
    
    for phrase in ai_phrases:
        if re.search(r'\b' + phrase + r'\b', text_lower):
            score += 25
            found_phrases.append(phrase)
            
    # Check for perfect, long sentences which is common in AI
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if len(sentences) > 0:
        avg_len = sum(len(s.split()) for s in sentences) / len(sentences)
        if avg_len > 18:
            score += 15
            
    # Normalize score
    score = min(98, score)
    
    context = ""
    if score > 60:
        context = f"High probability of AI generation. Found phrases like: {', '.join(found_phrases[:2])}"
    elif score > 30:
        context = "Moderate AI language patterns observed."
    else:
        context = "Appears to be human-written."
        
    return score, context
