# CloudOps Intelligence

CloudOps Intelligence is an AI cost optimization platform. It uses a Langgraph-based AI agent to analyze infrastructure across multi-cloud providers, detect waste, and proactively suggest cost-saving measures via automated scans. The platform consists of a React/Vite frontend and a FastAPI backend with Postgres, Redis, and Localstack for emulation.

## Tech Stack
* **Frontend:** React, Vite, TypeScript, Recharts, Framer Motion
* **Backend:** FastAPI, SQLAlchemy, Celery
* **Agent:** Langgraph, Langchain, Ollama
* **Database & Cache:** PostgreSQL, Redis
* **Cloud Emulation:** LocalStack (AWS)

## Directory Structure
* `api/` - FastAPI backend application, routers, services, Alembic migrations, and SQLAlchemy models.
* `frontend/` - React frontend built with Vite, TypeScript, Recharts, and TailwindCSS (or similar UI components).
* `agent/` - Langgraph agent definitions, memory logic, scoring, and cloud scanner tools (AWS, Azure, GCP, SaaS).
* `infra/` - Docker Compose configuration for Postgres, Redis, Localstack, and Maildev.
* `data/` - Airflow DAGs and dbt models for data processing.
* `tests/` - E2E tests written using Playwright.
* `scripts/` - Utility scripts.

## Setup Instructions

### 1. Start Infrastructure
Run the Docker Compose file to start PostgreSQL, Redis, Localstack, and Maildev.
```bash
docker-compose -f infra/docker-compose.yml up -d
```

### 2. Setup Backend (FastAPI)
Install dependencies and run the API server.
```bash
cd api
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Setup Frontend (React)
Install dependencies and run the Vite development server.
```bash
cd frontend
npm install
npm run dev
```

### 4. Run Tests
Ensure both the frontend and backend are running before executing E2E tests.
```bash
pip install pytest pytest-playwright playwright
playwright install
python -m pytest tests/e2e/test_flows.py -v
```

## Current Status & Issues
- Initial E2E tests are added in `tests/e2e/test_flows.py`. Note that `test_login_and_dashboard` simulates Keycloak SSO and verifies dashboard components. Ensure your frontend is running on `http://localhost:5173` before running tests.
- Some tests currently expect SSO mock routing which may require configuration or updates in the playwright locators based on the current frontend UI.
