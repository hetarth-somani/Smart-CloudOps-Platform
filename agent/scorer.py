from typing import Dict, Any

def score_confidence(metrics: Dict[str, Any]) -> float:
    """
    Calculates finding confidence based on §4.4 rules.
    90-100%: >30 days, consistent
    70-89%: 14-30 days, minor variability
    50-69%: <14 days, high variability
    <50%: Insufficient data
    """
    days = metrics.get('days_measured', 0)
    
    if days >= 30:
        return 95.0
    elif days >= 14:
        return 80.0
    elif days > 0:
        return 60.0
    else:
        return 40.0

def score_risk(resource_type: str, tags: Dict[str, str] = None) -> str:
    """
    Calculates risk rating based on §4.5 rules.
    High: Prod subnet, DB with connections, 'critical' tag
    Medium: Prod with low traffic, SaaS seat
    Low: Non-prod, no dependencies
    """
    if tags is None:
        tags = {}
        
    tag_values = [v.lower() for k, v in tags.items() if isinstance(v, str)]
    
    if "critical" in tag_values or "prod" in tag_values or "production" in tag_values:
        return "High"
        
    if resource_type.upper() in ["RDS", "DATABASE"]:
        # If not explicitly dev/staging, assume Medium to High
        if not any(env in tag_values for env in ["dev", "staging", "test"]):
            return "High"
        return "Medium"
        
    if resource_type.upper() == "SAAS_SEAT":
        return "Medium"
        
    return "Low"
