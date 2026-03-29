from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..services.database import get_db
from ..models.domain import Action, ActionStatus, Finding, AuditLog
from datetime import datetime
import uuid

router = APIRouter(prefix="/api/actions", tags=["actions"])

@router.get("/")
def list_actions(db: Session = Depends(get_db)):
    """List all actions with their status."""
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

@router.post("/execute/{finding_id}")
def execute_action(finding_id: str, db: Session = Depends(get_db)):
    """Create and immediately approve an action for a finding."""
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        return {"error": "Finding not found"}

    # Check if action already exists
    existing = db.query(Action).filter(Action.finding_id == finding_id).first()
    if existing:
        return {"error": "Action already exists", "action_id": existing.id, "status": existing.status.value}

    action = Action(
        id=str(uuid.uuid4()),
        finding_id=finding_id,
        status=ActionStatus.APPROVED,
        approved_by="hackathon-demo-user",
        approved_at=datetime.utcnow()
    )
    db.add(action)

    # Audit log
    log = AuditLog(
        id=str(uuid.uuid4()),
        action_id=action.id,
        actor="hackathon-demo-user",
        event_type="ACTION_APPROVED",
        details={"finding_description": finding.description, "saving": finding.monthly_saving}
    )
    db.add(log)
    db.commit()

    return {
        "message": "Action approved and queued for execution",
        "action_id": action.id,
        "status": "Approved",
        "finding": finding.description,
        "saving": finding.monthly_saving
    }

@router.post("/execute-batch")
def execute_batch(finding_ids: list[str], db: Session = Depends(get_db)):
    """Approve multiple findings at once."""
    results = []
    for fid in finding_ids:
        finding = db.query(Finding).filter(Finding.id == fid).first()
        if not finding:
            continue
        existing = db.query(Action).filter(Action.finding_id == fid).first()
        if existing:
            continue
        action = Action(
            id=str(uuid.uuid4()),
            finding_id=fid,
            status=ActionStatus.APPROVED,
            approved_by="hackathon-demo-user",
            approved_at=datetime.utcnow()
        )
        db.add(action)
        results.append({"id": action.id, "finding_id": fid, "saving": finding.monthly_saving})
    db.commit()
    return {"approved": len(results), "actions": results}
