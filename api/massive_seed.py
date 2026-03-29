import random
import uuid
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models.domain import Base, Resource, Finding, RiskLevel
import os
from dotenv import load_dotenv

# Load config
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./cloudops.db")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

PROVIDERS = ["AWS", "Azure", "GCP"]
RESOURCE_TYPES = {
    "AWS": ["EC2Instance", "RDSDatabase", "S3Bucket", "LambdaFunction", "NATGateway"],
    "Azure": ["VirtualMachine", "SQLDatabase", "StorageAccount", "AppService"],
    "GCP": ["ComputeInstance", "CloudSQL", "StorageBucket", "BigQueryDataset"]
}

FINDING_TEMPLATES = [
    ("Unused {type}", "Resource has 0 ingress traffic for 30 days.", 40, 200, RiskLevel.HIGH),
    ("Underutilized {type}", "Avg CPU < 5% during peak hours.", 15, 80, RiskLevel.MEDIUM),
    ("Oversized {type}", "Peak memory usage < 20% of allocated capacity.", 50, 300, RiskLevel.MEDIUM),
    ("Stale Snapshot for {type}", "Old backup (> 90 days) without rotation.", 5, 25, RiskLevel.LOW),
    ("Zombie {type}", "Running but not attached to any application load balancer.", 100, 500, RiskLevel.HIGH)
]

def generate_massive_data(count=100):
    db = SessionLocal()
    print(f"Generating {count} high-impact findings for the hackathon stage...")
    
    # 1. Clear existing to ensure clean demo
    db.query(Finding).delete()
    db.query(Resource).delete()
    db.commit()

    resources = []
    findings = []

    for i in range(count):
        provider = random.choice(PROVIDERS)
        res_type = random.choice(RESOURCE_TYPES[provider])
        res_id = f"{provider.lower()}-{res_type.lower()}-{uuid.uuid4().hex[:8]}"
        
        res = Resource(
            id=res_id,
            provider=provider,
            resource_type=res_type,
            name=f"prod-{res_type.lower()}-{i:03}"
        )
        resources.append(res)
        
        # Create 1-2 findings per resource
        template = random.choice(FINDING_TEMPLATES)
        saving = random.uniform(template[2], template[3])
        
        finding = Finding(
            id=str(uuid.uuid4()),
            resource_id=res_id,
            description=template[0].format(type=res_type),
            evidence={"metric": template[1], "detected_at": datetime.utcnow().isoformat()},
            proposed_action="Automated Right-sizing" if "Underutilized" in template[0] else "Decommission",
            monthly_saving=round(saving, 2),
            risk_level=template[4],
            confidence=round(random.uniform(85, 100), 1)
        )
        findings.append(finding)

    db.add_all(resources)
    db.commit()
    db.add_all(findings)
    db.commit()
    
    total_savings = sum(f.monthly_saving for f in findings)
    print(f"✅ Success! Total of {count} findings generated.")
    print(f"💰 Potential Monthly Savings: ${total_savings:,.2f}")
    db.close()

if __name__ == "__main__":
    generate_massive_data(100)
