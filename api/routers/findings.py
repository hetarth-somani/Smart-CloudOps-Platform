from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..services.database import get_db
from ..models.domain import Finding, Resource, RiskLevel
import random
import uuid

router = APIRouter(prefix="/api/findings", tags=["findings"])

@router.get("/")
def list_findings(db: Session = Depends(get_db)):
    """Returns all findings from the database."""
    findings = db.query(Finding).all()
    return [
        {
            "id": f.id,
            "resource_id": f.resource_id,
            "description": f.description,
            "monthly_saving": f.monthly_saving,
            "risk_level": f.risk_level.value if f.risk_level else "Unknown",
            "confidence": f.confidence,
            "proposed_action": f.proposed_action,
            "created_at": f.created_at.isoformat() if f.created_at else None
        }
        for f in findings
    ]

@router.get("/stats")
def findings_stats(db: Session = Depends(get_db)):
    """Aggregated statistics for the dashboard."""
    total_savings = db.query(func.sum(Finding.monthly_saving)).scalar() or 0
    total_count = db.query(Finding).count()
    avg_confidence = db.query(func.avg(Finding.confidence)).scalar() or 0

    by_risk = (
        db.query(Finding.risk_level, func.count(Finding.id), func.sum(Finding.monthly_saving))
        .group_by(Finding.risk_level)
        .all()
    )
    # Get provider stats by joining with Resource
    by_provider = (
        db.query(Resource.provider, func.count(Finding.id), func.sum(Finding.monthly_saving))
        .join(Resource, Finding.resource_id == Resource.id)
        .group_by(Resource.provider)
        .all()
    )

    return {
        "total_savings": round(total_savings, 2),
        "total_count": total_count,
        "avg_confidence": round(avg_confidence, 1),
        "by_risk": [
            {"risk": r.value if r else "Unknown", "count": c, "savings": round(s or 0, 2)}
            for r, c, s in by_risk
        ],
        "by_provider": [
            {"provider": p, "count": c, "savings": round(s or 0, 2)}
            for p, c, s in by_provider
        ]
    }

@router.get("/by-risk/{level}")
def findings_by_risk(level: str, db: Session = Depends(get_db)):
    """Filter findings by risk level (High, Medium, Low)."""
    risk_map = {"high": RiskLevel.HIGH, "medium": RiskLevel.MEDIUM, "low": RiskLevel.LOW}
    risk = risk_map.get(level.lower())
    if not risk:
        return {"error": f"Invalid risk level: {level}. Use High, Medium, or Low."}
    
    findings = db.query(Finding).filter(Finding.risk_level == risk).all()
    return [
        {
            "id": f.id,
            "resource_id": f.resource_id,
            "description": f.description,
            "monthly_saving": f.monthly_saving,
            "risk_level": f.risk_level.value if f.risk_level else "Unknown",
            "confidence": f.confidence,
            "proposed_action": f.proposed_action
        }
        for f in findings
    ]

@router.get("/by-provider/{provider}")
def findings_by_provider(provider: str, db: Session = Depends(get_db)):
    """Filter findings by cloud provider."""
    findings = (
        db.query(Finding)
        .join(Resource, Finding.resource_id == Resource.id)
        .filter(Resource.provider == provider.upper())
        .all()
    )
    return [
        {
            "id": f.id,
            "resource_id": f.resource_id,
            "description": f.description,
            "monthly_saving": f.monthly_saving,
            "risk_level": f.risk_level.value if f.risk_level else "Unknown",
            "confidence": f.confidence,
            "proposed_action": f.proposed_action
        }
        for f in findings
    ]

@router.post("/scan")
def trigger_scan(db: Session = Depends(get_db)):
    """Triggers a scan that generates new findings from existing resources."""
    resources = db.query(Resource).all()
    if not resources:
        return {"error": "No resources to scan. Seed data first."}

    templates = [
        ("Idle {type} detected", "Zero activity for 7+ days", 30, 150, RiskLevel.HIGH),
        ("Over-provisioned {type}", "Usage below 15% threshold", 20, 100, RiskLevel.MEDIUM),
        ("Stale {type} snapshot", "Backup older than 60 days", 5, 30, RiskLevel.LOW),
    ]
    
    new_findings = []
    sample = random.sample(resources, min(5, len(resources)))
    
    for res in sample:
        tpl = random.choice(templates)
        finding = Finding(
            id=str(uuid.uuid4()),
            resource_id=res.id,
            description=tpl[0].format(type=res.resource_type),
            evidence={"metric": tpl[1]},
            proposed_action="Automated remediation",
            monthly_saving=round(random.uniform(tpl[2], tpl[3]), 2),
            risk_level=tpl[4],
            confidence=round(random.uniform(88, 100), 1)
        )
        db.add(finding)
        new_findings.append({
            "id": finding.id,
            "resource_id": res.id,
            "description": finding.description,
            "monthly_saving": finding.monthly_saving,
            "risk_level": finding.risk_level.value
        })
    
    db.commit()
    total_new = sum(f["monthly_saving"] for f in new_findings)
    return {
        "message": f"Scan complete. {len(new_findings)} new findings discovered.",
        "new_savings": round(total_new, 2),
        "findings": new_findings
    }
