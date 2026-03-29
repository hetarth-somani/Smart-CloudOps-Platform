from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models.domain import Base, Resource, Finding, Action, ActionStatus, RiskLevel
from datetime import datetime, timedelta
import uuid
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://cloudops:password@localhost:5432/cloudops")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def seed_data():
    """Seeds the database with high-impact mock waste for the hackathon demo."""
    db = SessionLocal()
    
    # 1. Clear existing (safe for hackathon mock)
    # Base.metadata.drop_all(bind=engine)
    # Base.metadata.create_all(bind=engine)
    
    print("Seeding hackathon data...")

    # Mock AWS Resources
    r1 = Resource(id="i-0abcd1234efgh5678", provider="AWS", resource_type="EC2", name="legacy-api-node")
    r2 = Resource(id="db-prod-replica", provider="AWS", resource_type="RDS", name="prod-replica-unused")
    r3 = Resource(id="vm-marketing-test", provider="Azure", resource_type="Virtual Machine", name="marketing-test-vm")
    
    db.add_all([r1, r2, r3])
    db.commit()

    # Mock Findings (The $ WOW factor for judges)
    f1 = Finding(
        id=str(uuid.uuid4()),
        resource_id=r1.id,
        description="EC2 instance m5.xlarge is underutilized (avg CPU < 2%) over 30 days.",
        evidence={"avg_cpu": 1.2, "days": 30},
        proposed_action="resize_to_t3_medium",
        monthly_saving=165.00,
        risk_level=RiskLevel.MEDIUM,
        confidence=98.0
    )
    
    f2 = Finding(
        id=str(uuid.uuid4()),
        resource_id=r2.id,
        description="RDS DB Instance has had 0 connections for 14 consecutive days.",
        evidence={"connections": 0, "idle_days": 14},
        proposed_action="snapshot_and_delete",
        monthly_saving=420.00,
        risk_level=RiskLevel.HIGH,
        confidence=100.0
    )

    db.add_all([f1, f2])
    db.commit()
    
    print("Demo data seeded successfully! Ready for the stage.")
    db.close()

if __name__ == "__main__":
    seed_data()
