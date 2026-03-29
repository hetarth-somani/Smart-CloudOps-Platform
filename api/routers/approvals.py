from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from ..services.database import get_db
from ..services.token_service import validate_approval_token
from ..models.domain import Action, ActionStatus, Approval, AuditLog
from datetime import datetime
import uuid

router = APIRouter(prefix="/api/approvals", tags=["approvals"])

@router.get("/")
def list_approvals(db: Session = Depends(get_db)):
    """List all pending and completed actions (the approval queue)."""
    actions = db.query(Action).all()
    return [
        {
            "id": a.id,
            "finding_id": a.finding_id,
            "status": a.status.value if a.status else "Unknown",
            "approved_by": a.approved_by,
            "approved_at": a.approved_at.isoformat() if a.approved_at else None,
            "executed_at": a.executed_at.isoformat() if a.executed_at else None,
        }
        for a in actions
    ]

@router.post("/approve")
def approve_action(token: str = Query(...), db: Session = Depends(get_db)):
    """Approve an action using a JWT token from URL parameter."""
    try:
        payload = validate_approval_token(token)
        action_id = payload.get("action_id")
        
        action = db.query(Action).filter(Action.id == action_id).first()
        if not action:
            raise HTTPException(status_code=404, detail="Action not found")
        
        action.status = ActionStatus.APPROVED
        action.approved_by = "jwt-approval"
        action.approved_at = datetime.utcnow()
        
        log = AuditLog(
            id=str(uuid.uuid4()),
            action_id=action.id,
            actor="jwt-approval",
            event_type="ACTION_APPROVED_VIA_TOKEN",
            details={"token_jti": payload.get("jti")}
        )
        db.add(log)
        db.commit()
        
        return {"message": "Action approved successfully", "action_id": action_id}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
