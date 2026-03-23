import random

def analyze_behavior(reviewer_id):
    """
    Simulates fetching a user's behavior profile from a database
    and calculates a Reviewer Authenticity Score (0-100).
    Real world implementations would query a DB for history.
    """
    if not reviewer_id:
        # Anonymous or guest review
        return 50, "Medium", {
            "total_reviews": 1, 
            "reviews_per_day": 1, 
            "duplicate_reviews_count": 0
        }

    # Simulate Database Fetching based on simple string hashing
    # so the same reviewer_id triggers same results
    hash_val = sum(ord(c) for c in reviewer_id)
    
    # Generate plausible but deterministic stats
    total_reviews = (hash_val % 50) + 1 
    reviews_per_day = (hash_val % 10) + 1
    
    # If a user posts 10+ reviews a day it's suspicious
    # If they have < 3 reviews total, they are newer (neutral)
    
    duplicate_reviews_count = (hash_val % 3)
    
    # Base score
    score = 100
    
    if reviews_per_day > 5:
        score -= 30
    if reviews_per_day > 10:
        score -= 20
        
    if duplicate_reviews_count > 0:
        score -= (duplicate_reviews_count * 15)
        
    if total_reviews < 2:
        score -= 5
        
    score = max(0, min(100, score))
    
    suspicion_level = "Low"
    if score < 70:
        suspicion_level = "Medium"
    if score < 40:
        suspicion_level = "High"
        
    metrics = {
        "reviewer_id": reviewer_id,
        "total_reviews": total_reviews,
        "reviews_per_day": reviews_per_day,
        "duplicate_reviews_count": duplicate_reviews_count
    }
    
    return score, suspicion_level, metrics
