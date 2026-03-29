import sys
import os
from pathlib import Path

# Ensure the parent 'cloudops-intelligence' directory is in the Python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routers import findings, approvals, reports, resources, actions
from api.services.tenant_middleware import TenantMiddleware
from celery import Celery
from dotenv import load_dotenv

# Load hackathon environment variables
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

app = FastAPI(
    title="CloudOps Intelligence API", 
    description="AI cost optimization backend (Hackathon Edition)",
    version="1.0.0-beta"
)

# CORS Setup for React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In hackathon, allow all
    allow_methods=["*"],
    allow_headers=["*"],
)

# Multi-tenant boundary middleware
app.add_middleware(TenantMiddleware)

# Include Routers
app.include_router(findings.router)
app.include_router(approvals.router)
app.include_router(reports.router)
app.include_router(resources.router)
app.include_router(actions.router)

# Celery Configuration for LocalStack/Redis
celery_app = Celery(
    "cloudops_tasks",
    broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://localhost:6379/0")
)

@app.get("/")
def read_root():
    return {
        "status": "active", 
        "mode": "hackathon-local",
        "services": ["AWS (LocalStack)", "LLM (Ollama)", "Email (MailDev)"]
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    # When running `python main.py`, this cleanly starts the API server
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
