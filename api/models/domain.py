from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON, Enum
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()

class RiskLevel(enum.Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

class ActionStatus(enum.Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    EXECUTING = "Executing"
    DONE = "Done"
    HELD = "Held"
    REJECTED = "Rejected"
    REVERTED = "Reverted"

class ScanRun(Base):
    __tablename__ = "scan_runs"
    
    id = Column(String, primary_key=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String) # RUNNING, COMPLETED, FAILED
    provider = Column(String) # AWS, Azure, GCP, SaaS
    findings_count = Column(Integer, default=0)
    
    findings = relationship("Finding", back_populates="scan_run")

class Resource(Base):
    __tablename__ = "resources"
    
    id = Column(String, primary_key=True)
    provider = Column(String, nullable=False)
    resource_type = Column(String, nullable=False) # e.g. "EC2", "RDS", "Datadog Seat"
    name = Column(String, nullable=True)
    tags = Column(JSON, nullable=True)
    
    findings = relationship("Finding", back_populates="resource")
    holds = relationship("Hold", back_populates="resource")

class Finding(Base):
    __tablename__ = "findings"
    
    id = Column(String, primary_key=True)
    scan_run_id = Column(String, ForeignKey("scan_runs.id"))
    resource_id = Column(String, ForeignKey("resources.id"))
    
    description = Column(Text, nullable=False)
    evidence = Column(JSON, nullable=False)
    proposed_action = Column(String, nullable=False)
    monthly_saving = Column(Float, default=0.0)
    risk_level = Column(Enum(RiskLevel), default=RiskLevel.LOW)
    confidence = Column(Float, nullable=False) # 0.0 to 100.0
    rollback_plan = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    scan_run = relationship("ScanRun", back_populates="findings")
    resource = relationship("Resource", back_populates="findings")
    actions = relationship("Action", back_populates="finding")

class Action(Base):
    __tablename__ = "actions"
    
    id = Column(String, primary_key=True)
    finding_id = Column(String, ForeignKey("findings.id"))
    status = Column(Enum(ActionStatus), default=ActionStatus.PENDING)
    
    approved_by = Column(String, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    executed_at = Column(DateTime, nullable=True)
    
    terraform_state_ref = Column(String, nullable=True)
    
    finding = relationship("Finding", back_populates="actions")
    approvals = relationship("Approval", back_populates="action")

class Approval(Base):
    __tablename__ = "approvals"
    
    id = Column(String, primary_key=True)
    action_id = Column(String, ForeignKey("actions.id"))
    token_jti = Column(String, unique=True, nullable=False)
    
    issued_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    used_at = Column(DateTime, nullable=True)
    
    channel = Column(String) # PDF, Slack, Web
    
    action = relationship("Action", back_populates="approvals")

class Hold(Base):
    __tablename__ = "holds"
    
    id = Column(String, primary_key=True)
    resource_id = Column(String, ForeignKey("resources.id"))
    
    placed_by = Column(String, nullable=False)
    placed_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    reason = Column(Text, nullable=True)
    
    resource = relationship("Resource", back_populates="holds")

class AuditLog(Base):
    __tablename__ = "audit_log"
    
    id = Column(String, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    action_id = Column(String, ForeignKey("actions.id"), nullable=True)
    actor = Column(String, nullable=False) # "System", "Agent", or User email
    event_type = Column(String, nullable=False)
    details = Column(JSON, nullable=True)
