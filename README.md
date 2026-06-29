# CloudOps Intelligence Platform (Hackathon Edition)

An AI-powered cloud cost optimization platform that analyzes multi-cloud (AWS, Azure, GCP) and SaaS infrastructure, scores findings using local AI, and provides automated remediation strategies. 

## 🌟 Key Features

- **Multi-Cloud Scanning:** Integrates with AWS, Azure, GCP, and SaaS platforms to aggregate resource and cost data.
- **AI-Driven Insights:** Uses local LLMs (via Ollama) and LangGraph to analyze infrastructure, identify cost-saving opportunities, and provide actionable recommendations.
- **Automated Remediation:** Executes approved optimizations and changes safely using Terraform.
- **Human-in-the-Loop Approvals:** Workflow ensuring that critical infrastructure changes are reviewed before execution.
- **Multi-Tenant Support:** Designed with built-in multi-tenant boundary middlewares.

## 🏗️ Architecture

The platform is designed as a modern, decoupled architecture tailored for local execution during a hackathon:

- **Backend:** **FastAPI** provides a high-performance REST API. **SQLAlchemy** (with SQLite/PostgreSQL) and **Alembic** manage the database and migrations.
- **AI Agent Engine:** Built on **LangGraph** and **LangChain**. It coordinates a multi-step graph to scan clouds, analyze risks, and reason on next steps using **Ollama** (Llama3).
- **Task Queue:** Asynchronous operations and long-running cloud scans are handled by **Celery** and **Redis**.
- **Frontend:** A responsive, interactive UI built with **React**, **Vite**, **Tailwind CSS**, and **Recharts**.
- **Infrastructure Services:** Relies on **LocalStack** to mock AWS services, mocked environments for Azure/GCP, and **MailDev** for local SMTP testing.

## 🔄 Workflow

### AI Agent Workflow
1. **Scan (`scan_clouds`):** Parallel scanners aggregate findings from AWS (LocalStack), Azure (Mock), and SaaS providers.
2. **Analyze (`analyze_and_score`):** Each finding is scored based on potential monthly cost savings, confidence, and associated risk metrics.
3. **Reason (`reason_next_action`):** The LLM reviews the scored findings to formulate a strategic remediation recommendation (e.g., waiting for human approval).

### User Workflow
1. The user logs into the React frontend and triggers or schedules a cloud environment scan.
2. The agent generates a comprehensive report of cost-saving findings.
3. The user reviews the findings and recommendations.
4. The user approves an action (Human-in-the-loop).
5. The backend dispatches a Celery task that uses the `terraform_executor` to apply the changes safely.

## 📂 Directory Structure

```text
cloudops-intelligence/
├── agent/            # LangGraph agent definitions, memory, and tool integrations
│   └── tools/        # Cloud scanners (AWS, Azure, GCP, SaaS) and Terraform executor
├── api/              # FastAPI application
│   ├── models/       # SQLAlchemy database models
│   ├── routers/      # API endpoints (findings, approvals, reports, resources, actions)
│   ├── schemas/      # Pydantic validation schemas
│   └── services/     # Core business logic and middleware
├── frontend/         # React + Vite UI application
├── terraform/        # Terraform modules for infrastructure remediation
├── kubernetes/       # K8s deployment manifests
├── tests/            # Test suites
├── scripts/          # Helper and utility scripts
├── reports/          # Generated system and cost reports
├── .env              # Environment configuration
└── README.md         # This documentation
```

## 🚀 Getting Started

### Prerequisites
Ensure you have the following installed locally:
- **Python 3.10+**
- **Node.js 18+** & **npm**
- **Redis** (for Celery broker)
- **LocalStack** (for mocking AWS)
- **Ollama** (for local LLM execution)
- **MailDev** (for local email capture)

### Setup Instructions

1. **Environment Configuration:**
   Ensure your `.env` file is present in the root directory and configured correctly (refer to `.env.example` if applicable).

2. **Start Local Infrastructure:**
   - Start **Redis** server: `redis-server`
   - Start **LocalStack**: `localstack start`
   - Start **MailDev**: `maildev`
   - Start **Ollama** and pull the required model:
     ```bash
     ollama run llama3
     ```

3. **Backend Setup (FastAPI):**
   ```bash
   # Install dependencies
   pip install -r api/requirements.txt
   
   # Run database migrations
   alembic upgrade head
   
   # Optional: Seed the database with demo data
   python api/seed_demo_data.py
   
   # Start the API server
   python api/main.py
   ```
   The API will be available at `http://localhost:8000`.

4. **Frontend Setup (React/Vite):**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   The frontend will be available at `http://localhost:5173`.
