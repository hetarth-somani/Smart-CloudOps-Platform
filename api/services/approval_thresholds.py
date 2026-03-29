def route_approval(finding_amount: float, risk_level: str) -> str:
    """
    §6.3 Multi-Channel Approval Loop threshold engine.
    Routes an optimization finding to the appropriate approval tier
    based on the projected monthly savings and risk level.
    """
    # High Risk findings bypass dollar thresholds and always require Executive review
    if risk_level.lower() == "high":
        return "executive"
        
    # Tier 1: Engineering Sandbox (<$500)
    if finding_amount < 500.00:
        return "engineer"
        
    # Tier 2: Management Approval ($500 - $5,000)
    elif finding_amount <= 5000.00:
        return "manager"
        
    # Tier 3: Executive Override (>$5,000)
    else:
        return "executive"
