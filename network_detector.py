from database import get_user_stats, log_cluster_flag

def check_network_clusters(reviewer_id):
    """
    Simulates checking a user's database history for suspicious clustering.
    Returns boolean and an array of reason/cluster details.
    """
    if not reviewer_id:
        return False, []
        
    clusters = []
    is_suspicious = False
    
    # Ask Database for Real Stats
    total, last_24h = get_user_stats(reviewer_id)
    
    if last_24h >= 3:
        reason = f"Network Cluster: User {reviewer_id} posted {last_24h} reviews within 24 hours."
        clusters.append(reason)
        is_suspicious = True
        log_cluster_flag(reviewer_id, "High Velocity Burst")
        
    if total > 15:
        reason = f"Network Cluster: User {reviewer_id} forms an anomalous metadata cluster ({total} total lifetime hits)."
        clusters.append(reason)
        is_suspicious = True
        log_cluster_flag(reviewer_id, "Anomalous Volume")
        
    return is_suspicious, clusters
