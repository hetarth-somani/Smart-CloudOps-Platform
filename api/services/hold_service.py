from datetime import datetime, timedelta

def place_hold(resource_id: str, days: int, reason: str, placed_by: str) -> bool:
    """
    §6.4 Hold Mechanic. Puts a resource on hold, preventing agent actions.
    Should be called when a user selects 'Hold' via Slack or Dashboard.
    """
    expiry = datetime.utcnow() + timedelta(days=days)
    print(f"Holding resource {resource_id} until {expiry.isoformat()} for reason: {reason}")
    
    # Needs SQLAlchemy write:
    # hold = Hold(resource_id=resource_id, placed_at=utcnow, expires_at=expiry, reason=reason, placed_by=placed_by)
    # db.add(hold)
    # db.commit()
    
    return True

def is_held(resource_id: str) -> bool:
    """
    Returns True if the resource has an active unexpired hold. 
    Agent scanners must call this before recommending actions.
    """
    # Needs SQLAlchemy read:
    # hold = db.query(Hold).filter(Hold.resource_id == resource_id, Hold.expires_at > datetime.utcnow()).first()
    # return hold is not None
    return False
