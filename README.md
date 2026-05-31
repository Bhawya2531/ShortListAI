# ShortList AI

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.x-blue)](https://www.typescriptlang.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18.x-blue)](https://reactjs.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.0.20+-purple)](https://python.langchain.com/docs/langgraph)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**ShortList AI** is an intelligent, multi‑agent hiring platform that uses sequential decision‑making to evaluate candidates fairly and efficiently. By combining a LangGraph‑based reasoning pipeline, a FastAPI backend, and a React frontend, ShortList AI automates resume screening, provides explainable match scores, and gives both recruiters and candidates real‑time feedback – all while keeping bias and auditability at the forefront.

> 🔗 **Repository:** [github.com/AdwikaVishal/ShortListAI](https://github.com/AdwikaVishal/ShortListAI)

---

## 📌 Table of Contents

- [Problem Statement](#problem-statement)
- [The Solution](#the-solution)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Key Features](#key-features)
- [Getting Started](#getting-started)
- [Development Guide](#development-guide)
- [Testing](#testing)
- [Deployment](#deployment)
- [Implementation Roadmap](#implementation-roadmap)
- [Future Scope](#future-scope)
- [Contributing](#contributing)
- [License](#license)
- [Contact](#contact)

---

## 🚨 Problem Statement

Traditional hiring systems are broken:

- **Bad hires** cost companies **over $17,000** on average.
- **75% of resumes** are filtered out by ATS before a human ever sees them.
- **88% of employers** admit that their ATS regularly rejects qualified candidates.
- **1 in 5 people** are neurodivergent, yet their talent is frequently overlooked because of rigid keyword matching[reference:0][reference:1].

ShortList AI was built to fix these issues – moving from outdated keyword filters to **skills‑first, fairer, and smarter hiring**.

---

## 💡 The Solution: A Sequential Multi‑Agent Hiring Intelligence Pipeline

ShortList AI replaces the traditional “black box” screening process with a **transparent, multi‑agent workflow**:

1. **Candidate Expresses Interest** – a candidate applies to a job opening.
2. **Background Evaluation Pipeline** – a LangGraph orchestration of six specialised AI agents analyses the candidate’s resume, the job description, and other contextual data.
3. **Explainable Scoring** – the pipeline produces a match score (0–100), a clear recommendation (YES / MAYBE / NO), a list of strengths & gaps, and a human‑readable “why fit” explanation.
4. **Recruiter Action** – the recruiter sees the evaluation on their dashboard and can shortlist or reject the candidate with a single click.
5. **Real‑time Updates** – both the candidate and the recruiter receive live updates (via polling and toast notifications), eliminating the need for manual refreshes[reference:2].

> This is not a “black box” AI. Every decision is auditable, explainable, and designed to reduce bias.

---

## 🧠 System Architecture

The architecture is split into a backend orchestration layer, a set of specialised AI agents, and a frontend for both recruiters and candidates.

```mermaid
graph LR
    A[Candidate] -->|Applies| B[FastAPI Backend]
    B -->|Triggers| C[LangGraph Orchestrator]
    C --> D[Resume Parser Agent]
    C --> E[Job Desc Analyzer]
    C --> F[Skill Matcher]
    C --> G[Experience Evaluator]
    C --> H[Cultural Fit Agent]
    C --> I[Explanation Generator]
    D --> J[Qdrant Vector Store]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> K[PostgreSQL]
    K --> L[Recruiter Dashboard]
    K --> M[Candidate Dashboard]
    L -->|Shortlist/Reject| B
FastAPI – serves the REST API and authentication.
LangGraph – orchestrates the sequential multi‑agent workflow, manages state, and provides built‑in observability.
Qdrant – vector database for semantic similarity between resumes and job descriptions.
PostgreSQL – stores user profiles, jobs, evaluations, and recruiter actions.
React + TypeScript – modern, type‑safe frontend with separate dashboards for recruiters and candidates.
🛠 Technology Stack

Area	Technologies
Backend	Python 3.10+, FastAPI, SQLAlchemy, Pydantic, Alembic
AI / Orchestration	LangGraph, LangChain, Groq (LLaMA 3.3 70B), XGBoost
Vector Database	Qdrant
Relational Database	PostgreSQL
Caching	Redis
Task Queue / Durable Execution	Temporal (planned), Celery (interim)
Frontend	React 18, TypeScript, Tailwind CSS, React Router, react‑hot‑toast
Authentication	JWT (JSON Web Tokens)
Containerisation	Docker, Docker Compose
Monitoring	OpenTelemetry (traces), Prometheus + Grafana (planned)
Testing	pytest (backend), Jest + React Testing Library (frontend)
📁 Project Structure

text
ShortListAI/
├── .kiro/specs/voice-interview-bot/   # Voice interview bot specification
├── Backend/                            # FastAPI backend
│   ├── agents/                         # LangGraph agent definitions
│   ├── api.py                          # REST endpoints (auth, evaluations, actions)
│   ├── models.py                       # SQLAlchemy models
│   ├── run.py                          # Entry point for the backend server
│   ├── .env.example                    # Example environment variables
│   └── test_evaluation_flow.py         # Automated flow test
├── frontend/                           # React + TypeScript frontend
│   ├── src/
│   │   ├── pages/
│   │   │   ├── candidate/              # Candidate dashboard and applications
│   │   │   └── recruiter/              # Recruiter dashboard and candidate lists
│   │   ├── components/                 # Reusable UI components
│   │   └── App.tsx                     # Main app entry
│   └── package.json
├── agents/                             # Standalone agent logic (if any)
├── api/                                # Additional API helpers
├── audit_reports/                      # Generated audit logs
├── cache/                              # Caching layer helpers
├── core/                               # Core business logic
├── ml/                                 # ML models and training scripts
├── models/                             # Data models
├── orchestration/                      # Temporal / LangGraph orchestration code
├── real_voice_bot/                     # Voice interview bot module
├── repositories/                       # Database repository layer
├── scripts/                            # Utility scripts
├── security/                           # Encryption, SGX‑related code
├── tasks/                              # Background task definitions
├── telemetry/                          # Logging and OpenTelemetry setup
├── tests/                              # End‑to‑end and integration tests
├── uploads/                            # User‑uploaded resumes and files
├── Dockerfile                          # Multi‑stage Docker build
├── docker-compose.yml                  # Local development stack
└── README.md                           # This file
This structure is actively evolving. The main branch always contains the latest stable version.
✨ Key Features

Multi‑Agent Sequential Pipeline – Six specialised agents work together to evaluate a candidate, ensuring a thorough, bias‑aware analysis.
Explainable Match Scores – Every evaluation comes with a score, a clear recommendation, and a textual explanation (strengths, gaps, “why fit”).
Real‑time Updates – Candidates see evaluation progress (2‑second polls) and recruiter decisions (5‑second polls) without refreshing.
Recruiter Dashboard – View all candidates, their scores, and one‑click shortlist / reject actions that trigger instant notifications.
Candidate Dashboard – Track all applications, see evaluation status, and receive recruiter feedback.
Audit Trail – Every evaluation and recruiter action is logged, making the entire pipeline verifiable.
Dockerised Local Stack – Spin up the entire environment (backend, frontend, PostgreSQL, Redis, Qdrant) with a single command.
LLM‑Powered Reasoning – Uses Groq’s ultra‑fast LLaMA 3.3 70B model to generate rich, context‑aware evaluations in seconds.
🚀 Getting Started

Prerequisites

Python 3.10 or higher
Node.js 18+ and npm / yarn
Docker and Docker Compose (for the full stack)
PostgreSQL (or use the provided Docker image)
A Groq API key (for LLM evaluations)
1. Clone the Repository

bash
git clone https://github.com/AdwikaVishal/ShortListAI.git
cd ShortListAI
2. Backend Setup

bash
cd Backend
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
pip install -r requirements.txt
Copy the example environment file and fill in your credentials:

bash
cp .env.example .env
# Edit .env with your database URL, Groq API key, JWT secret, etc.
Run database migrations (if any) and start the backend:

bash
python run.py
The backend will be available at http://localhost:5000.

3. Frontend Setup

bash
cd ../frontend
npm install
npm run dev
The frontend will start on http://localhost:5173.

4. (Optional) Run with Docker Compose

From the project root:

bash
docker-compose up --build
This starts the backend, frontend, PostgreSQL, Redis, and Qdrant in a single stack. The services will be available at:

Frontend: http://localhost:3000
Backend API: http://localhost:5000
Qdrant dashboard: http://localhost:6333
💻 Development Guide

Environment Variables (Backend)

Create a .env file inside Backend/ with the following keys:

ini
DATABASE_URL=postgresql://user:password@localhost:5432/shortlistai
GROQ_API_KEY=your_groq_api_key_here
JWT_SECRET_KEY=your_jwt_secret
REDIS_URL=redis://localhost:6379/0
QDRANT_HOST=localhost
QDRANT_PORT=6333
See Backend/.env.example for the complete list of variables.
Running the Evaluation Pipeline Locally

Ensure the backend is running (python run.py).
Log in as a candidate and express interest in a job.
The pipeline will start automatically in the background.
Check the candidate dashboard – you should see the evaluation status change from pending → running → done within 10–30 seconds.
Adding New Agents

Agents are defined in Backend/agents/. Each agent is a LangGraph node that receives a state object and returns an updated state. To add a new agent:

Create a new file (e.g., new_agent.py) inside Backend/agents/.
Define the agent function, e.g.:

python
def new_agent(state: dict) -> dict:
    # process the state
    return updated_state
Register the agent in the main LangGraph workflow (located in orchestration/workflow.py).
🧪 Testing

Backend Tests

Run the automated evaluation flow test:

bash
cd Backend
python test_evaluation_flow.py
This test simulates a complete cycle: candidate applies → pipeline runs → recruiter shortlists → candidate sees the result.

API Testing with cURL

The API_TESTING_CURL.md file provides a full set of cURL commands for manual testing of authentication, evaluations, and recruiter actions. Quick example:

bash
export BASE_URL="http://localhost:5000/api"

# Login as candidate
curl -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"candidate@test.com","password":"password123"}'
Frontend Tests

bash
cd frontend
npm test          # runs Jest + React Testing Library
npm run test:ci   # for CI environments
🐳 Deployment

Production Build with Docker

A multi‑stage Dockerfile is provided for production builds:

bash
docker build -t shortlistai:latest .
docker run -p 5000:5000 -p 3000:3000 --env-file Backend/.env shortlistai:latest
Deploying to a Cloud Provider

Backend – can be deployed as a container on AWS ECS, Google Cloud Run, or Azure Container Instances.
Frontend – build with npm run build and serve the dist/ folder via any static hosting service (Netlify, Vercel, S3+CloudFront).
Database – use a managed PostgreSQL service (RDS, Cloud SQL, etc.).
Vector Database – Qdrant can be deployed via their cloud offering or self‑hosted.
For production, we strongly recommend enabling Temporal for durable workflow execution and OpenTelemetry for tracing (both are part of the Phase 2 roadmap).

🗺 Implementation Roadmap

The project follows a five‑phase plan:

Phase	Focus	Key Deliverables
1 – Core Platform	Stable multi‑agent pipeline	6 agents connected, LangGraph workflows, XGBoost ranking baseline, audit reports, Dockerised local stack
2 – Orchestrated Infrastructure	Distributed system	FastAPI microservices, Temporal orchestration, Qdrant vector migration, shared infra, OpenTelemetry
3 – Trust & Secure Architecture	Verifiable AI execution	Cryptographic audit chain, Gramine / SGX‑compatible design, TEE‑ready architecture
4 – Production ML	Enterprise ML lifecycle	Feast feature store, MLflow tracking, drift monitoring, recruiter feedback loops, model retraining pipeline
5 – Confidential AI & Enterprise Scale	Confidential deployment	Real SGX / SEV execution, confidential containers, hardware attestation, secure enclave inference, enterprise‑scale rollout
The main branch currently implements Phase 1 and parts of Phase 2.
🔮 Future Scope

LinkedIn Integration – Real‑time AI candidate ranking embedded directly in LinkedIn recruiter workflows, with one‑click shortlisting and explainable match scores.
Enterprise‑Grade Multi‑Tenant SaaS – Multi‑organisation support, isolated data environments, role‑based access control, and real‑time hiring analytics.
Predictive Retention Models – Models trained on longitudinal hiring outcome data to predict long‑term retention and performance trajectory – hiring for growth, not just fit.
End‑to‑End AI Interview Platform – Autonomous technical, behavioural, and HR interviews, including case studies and leadership scenarios, in 20+ languages.
Autonomous Hiring Automation – Fully automated end‑to‑end screening workflows, aiming for an 80% reduction in recruiter screening workload.
🤝 Contributing

We welcome contributions! Here’s how you can help:

Fork the repository and create your branch from main.
Run the existing tests to ensure everything is green.
Make your changes – add features, fix bugs, improve documentation.
Write tests for any new functionality.
Submit a pull request with a clear description of the changes.
Before submitting a PR, please ensure:

python test_evaluation_flow.py passes.
The frontend builds without errors (npm run build).
Your code follows the existing style (use black for Python, prettier for TypeScript).
All contributors must adhere to our Code of Conduct (to be added).

📄 License

This project is licensed under the MIT License – see the LICENSE file for details.

