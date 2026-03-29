from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..services.database import get_db
from ..models.domain import Resource, Finding

router = APIRouter(prefix="/api/resources", tags=["resources"])

@router.get("/")
def list_resources(provider: str = None, db: Session = Depends(get_db)):
    """List all resources, optionally filtered by provider."""
    query = db.query(Resource)
    if provider:
        query = query.filter(Resource.provider == provider)
    resources = query.all()
    return [
        {
            "id": r.id,
            "provider": r.provider,
            "resource_type": r.resource_type,
            "name": r.name,
            "findings_count": db.query(Finding).filter(Finding.resource_id == r.id).count(),
            "total_savings": db.query(func.sum(Finding.monthly_saving)).filter(Finding.resource_id == r.id).scalar() or 0
        }
        for r in resources
    ]

@router.get("/stats")
def resource_stats(db: Session = Depends(get_db)):
    """Aggregate resource counts by provider and type."""
    by_provider = (
        db.query(Resource.provider, func.count(Resource.id))
        .group_by(Resource.provider)
        .all()
    )
    by_type = (
        db.query(Resource.resource_type, func.count(Resource.id))
        .group_by(Resource.resource_type)
        .order_by(func.count(Resource.id).desc())
        .limit(10)
        .all()
    )
    return {
        "by_provider": [{"provider": p, "count": c} for p, c in by_provider],
        "by_type": [{"type": t, "count": c} for t, c in by_type],
        "total": db.query(Resource).count()
    }

@router.get("/{resource_id}")
def get_resource(resource_id: str, db: Session = Depends(get_db)):
    """Get a single resource with all its findings."""
    resource = db.query(Resource).filter(Resource.id == resource_id).first()
    if not resource:
        return {"error": "Resource not found"}
    findings = db.query(Finding).filter(Finding.resource_id == resource_id).all()
    return {
        "id": resource.id,
        "provider": resource.provider,
        "resource_type": resource.resource_type,
        "name": resource.name,
        "findings": [
            {
                "id": f.id,
                "description": f.description,
                "monthly_saving": f.monthly_saving,
                "risk_level": f.risk_level.value if f.risk_level else "Unknown",
                "confidence": f.confidence,
                "proposed_action": f.proposed_action
            }
            for f in findings
        ]
    }
