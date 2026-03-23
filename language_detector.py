from langdetect import detect, detect_langs

def detect_language(text):
    """
    Returns string of detected language and confidence (0-100%).
    eg: "English", 99.9
    """
    if not text or len(text.strip()) < 3:
        return "Unknown", 0.0
        
    try:
        # detect_langs returns list of objects: [en:0.99999]
        langs = detect_langs(text)
        if langs:
            top_lang = langs[0]
            code = top_lang.lang
            confidence = round(top_lang.prob * 100, 1)
            
            # Map common codes to full names
            lang_map = {
                'en': 'English', 'es': 'Spanish', 'fr': 'French',
                'de': 'German', 'zh-cn': 'Chinese', 'hi': 'Hindi',
                'ar': 'Arabic', 'ru': 'Russian', 'ja': 'Japanese',
                'pt': 'Portuguese', 'it': 'Italian'
            }
            
            full_name = lang_map.get(code, code.upper())
            return full_name, confidence
            
    except Exception:
        pass
        
    return "Unknown", 0.0
