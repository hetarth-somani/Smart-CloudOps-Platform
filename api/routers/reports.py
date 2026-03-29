from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..services.database import get_db
from ..services.report_generator import generate_pdf_report
from ..services.email_service import send_report_email
from ..models.domain import Finding, Resource
from datetime import datetime
import os

router = APIRouter(prefix="/api/reports", tags=["reports"])

@router.get("/")
def list_reports():
    """List historical reports (stored in-memory for hackathon)."""
    return {"data": [
        {"id": "rep-1", "date": "2026-03-28", "status": "Generated", "type": "Monthly"},
        {"id": "rep-2", "date": "2026-03-15", "status": "Generated", "type": "Weekly"},
    ]}

@router.post("/generate")
def trigger_report_generation(email_to: str = "exec@company.com", db: Session = Depends(get_db)):
    """Generates a PDF report from real database aggregates."""
    total_waste = db.query(func.sum(Finding.monthly_saving)).scalar() or 0
    total_findings = db.query(Finding).count()
    avg_conf = db.query(func.avg(Finding.confidence)).scalar() or 0

    metrics = {
        "total_waste": round(total_waste, 2),
        "projected_savings": round(total_waste * 0.85, 2),
        "total_findings": total_findings,
        "avg_confidence": round(avg_conf, 1)
    }

    findings_data = (
        db.query(Finding, Resource)
        .join(Resource, Finding.resource_id == Resource.id)
        .limit(20)
        .all()
    )

    findings_list = [
        {
            "provider": r.provider,
            "resource": r.name or r.id,
            "description": f.description,
            "monthly_saving": f.monthly_saving,
            "approval_token": "demo-token"
        }
        for f, r in findings_data
    ]

    pdf_filename = f"report_{datetime.now().strftime('%Y%m%d%H%M')}.pdf"
    pdf_path = os.path.join(os.environ.get("TEMP", "/tmp"), pdf_filename)

    try:
        generate_pdf_report(metrics, findings_list, pdf_path)
        send_report_email(email_to, "Monthly CloudOps Efficiency Report", pdf_path,
            "<p>Your Monthly CloudOps report is attached.</p>")
        return {"message": f"Report generated and emailed to {email_to}.", "metrics": metrics}
    except Exception as e:
        return {"message": f"Report generated (email skipped: {str(e)})", "metrics": metrics}
