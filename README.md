# Autonomous AI Billing & Dispute Resolution System

An AI-powered billing management and dispute investigation platform built with **FastAPI, React, PostgreSQL, pgvector, LangChain, LangGraph, and Google Gemini**.

The project combines a working billing application with an evolving Agentic AI layer. Existing backend services handle billing records and financial transactions, while the AI workflow is being developed to investigate billing questions, retrieve policy evidence, and recommend safe resolutions.

> **Project status:** In active development. Core billing modules, customer portal APIs, the RAG pipeline, and the initial LangGraph supervisor foundation are implemented. Specialized agent execution and end-to-end orchestration are in progress.

---

## Overview

The platform provides internal billing and support users with tools to manage customers, invoices, payments, disputes, refunds, and notifications. A separate customer portal provides customer-facing access to relevant account and billing information.

The longer-term goal is an AI-assisted investigation workflow that can:

- Understand billing-related questions and classify user intent.
- Inspect authorized invoice and payment information.
- Retrieve relevant billing and refund policies using RAG.
- Correlate evidence and explain billing discrepancies.
- Recommend dispute or refund resolutions.
- Route sensitive financial actions through explicit authorization and human approval.

**Financial correctness and security remain deterministic backend responsibilities.** An LLM may interpret information and propose a recommendation, but it must not independently calculate authoritative financial values, bypass authorization, or execute unapproved financial changes.

---

## Implemented Features

### Application and access control

- FastAPI backend and React + TypeScript frontend.
- JWT access and refresh token authentication.
- Session management, logout, and password changes.
- Argon2 password hashing.
- Role-based access control for Admin, Billing Staff, and Support Staff.
- Separate customer authentication and customer portal APIs.
- Protected endpoints and backend-side authorization checks.

### Billing operations

- Customer management, including customer status management.
- Invoice creation, line items, issuing, and lifecycle management.
- Payment recording and payment status management.
- Invoice payment summaries and outstanding balance calculations.
- Dispute creation, review, comments, and resolution status management.
- Refund creation and controlled refund status transitions.
- Notification records and in-app notification handling.

Billing operations use backend service logic and database transaction controls. Payment and refund operations include row-level locking and validation to protect financial state.

### Retrieval-Augmented Generation (RAG)

- Policy document ingestion and text extraction.
- Text chunking with overlap.
- Gemini embedding generation.
- PostgreSQL `pgvector` semantic retrieval.
- Full-text retrieval and hybrid search.
- Reciprocal Rank Fusion (RRF) to combine retrieval results.
- Gemini-based reranking of retrieved policy chunks.

The RAG pipeline is implemented as a reusable foundation for the planned Policy Research Agent. Retrieved policy content is treated as reference data, not as executable instructions.

### Agentic AI foundation

The initial multi-agent foundation has been implemented using LangGraph:

- Shared `AgentState` structure for workflow context and results.
- Input guardrails for query validation and unsafe request detection.
- Gemini-based intent classification.
- Deterministic supervisor planning based on supported intent categories.
- Output guardrails for validating the final response structure and evidence shape.
- Initial supervisor graph with input validation and planning nodes.

Specialized agents and their execution paths are the next development phase. The presence of the shared state and supervisor foundation does not mean the complete autonomous workflow is already available.

### Frontend experience

- React, TypeScript, Vite, and Tailwind CSS v4.
- Authenticated application layout and role-aware navigation.
- Customer, payment, dispute, and billing-related screens.
- API integration through Axios.
- Dashboard visualizations using Recharts.
- Responsive modal and table-based workflows.

---

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS v4 |
| Icons | Lucide React |
| Charts | Recharts |
| API client | Axios |
| Backend | Python, FastAPI |
| Validation | Pydantic |
| ORM | SQLAlchemy |
| Database | PostgreSQL 17 |
| Vector search | pgvector |
| Migrations | Alembic |
| Authentication | JWT |
| Password hashing | Argon2 |
| AI model | Google Gemini |
| AI framework | LangChain |
| Agent orchestration | LangGraph |
| RAG | Embeddings, semantic search, full-text search, hybrid retrieval, RRF, reranking |
| Testing | Pytest, HTTPX |
| Observability | Langfuse (planned integration) |

---

## Architecture

The application separates the user interface, API and authorization layer, deterministic billing services, data storage, and AI workflow.

```text
                       React Frontend
                              |
                              v
                       FastAPI Backend
                              |
                 Authentication + RBAC
                              |
                         API Layer
                              |
                  Deterministic Services
                              |
            +-----------------+------------------+
            |                 |                  |
        Customers          Invoices          Payments
            |                 |                  |
            +-----------------+------------------+
                              |
                   PostgreSQL + pgvector
                              |
                 AI / Agentic Workflow Layer
                              |
                    Supervisor Foundation
                              |
              +---------------+----------------+
              |                                |
        Input Guardrails                 Intent Planning
              |                                |
              +---------------+----------------+
                              |
                  Specialized Agents
                   (in development)
                              |
               Evidence and Output Validation
                              |
                Recommendation / Approval
                    (planned workflow)
```

### Current implementation boundary

The shared agent state, input guardrails, intent classifier, output validation, and initial supervisor planning graph are implemented. Specialized agents, complete conditional execution, human approval integration, and end-to-end AI workflows remain under development.

---

## Planned Multi-Agent Workflow

The intended agent responsibilities are:

| Agent | Planned responsibility | Status |
|---|---|---|
| Supervisor Agent | Classify requests, plan work, coordinate agents, and validate outcomes | Initial foundation implemented |
| Payment Verification Agent | Verify payment and invoice records using trusted backend services | Next |
| Policy Research Agent | Retrieve and explain applicable policy evidence using the RAG pipeline | Planned |
| Billing Analyst Agent | Investigate invoice and billing discrepancies | Planned |
| Dispute Resolution Agent | Combine billing and policy evidence to recommend dispute outcomes | Planned |
| Refund Agent | Prepare or coordinate eligible refund workflows subject to backend rules and approval | Planned |
| Notification Agent | Coordinate customer and staff notifications | Planned |

The agents will be integrated incrementally. The supervisor should only route to capabilities that are implemented and available. Financial state changes must go through authorized backend services rather than direct LLM-generated database operations.

---

## Repository Structure

The repository is organized by frontend, backend application layers, migrations, and tests. The exact contents may evolve as development continues.

```text
ai-billing-agent/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── guardrails/
│   │   ├── rag/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       └── endpoints/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── utils/
│   │   ├── config.py
│   │   └── main.py
│   ├── alembic/
│   │   └── versions/
│   ├── tests/
│   ├── .env.example
│   ├── requirements.txt
│   └── alembic.ini
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.ts
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.13+
- Node.js and npm
- PostgreSQL 17+
- PostgreSQL `pgvector` extension
- Git
- A Google Gemini API key for AI and RAG features

### 1. Clone the repository

```bash
git clone https://github.com/sivaprabu-k/ai-billing-agent.git
cd ai-billing-agent
```

### 2. Configure PostgreSQL

Create the application database:

```sql
CREATE DATABASE ai_billing_db;
```

Connect to `ai_billing_db` and enable pgvector:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

The local development configuration used by this project connects to PostgreSQL on port `5433`. Adjust the connection string if your local PostgreSQL instance uses a different port.

### 3. Set up the backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the `backend` directory. Use the repository's `.env.example` as the source of truth for the exact supported setting names.

At minimum, configure the database connection, JWT signing secret, and Gemini API key using the names expected by the current application configuration. Example values:

```env
DATABASE_URL=postgresql+psycopg://postgres:your_password@localhost:5433/ai_billing_db
JWT_SECRET_KEY=replace_with_a_long_random_secret
GEMINI_API_KEY=your_gemini_api_key
```

Do not commit `.env` files, credentials, API keys, or production secrets.

### 4. Run database migrations

From the `backend` directory:

```bash
alembic upgrade head
```

### 5. Start the backend

```bash
uvicorn app.main:app --reload
```

Backend base URL:

```text
http://localhost:8000
```

Swagger API documentation:

```text
http://localhost:8000/docs
```

### 6. Set up and start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend development URL:

```text
http://localhost:5173
```

---

## API Response Convention

The backend uses a consistent response envelope. A typical successful response looks like:

```json
{
  "status": true,
  "data": {},
  "status_code": 200,
  "message": "Request successful"
}
```

The actual `data` payload depends on the endpoint.

---

## Security and Financial Safety

Financial systems require stricter controls than ordinary conversational applications. This project follows these principles:

- Use `Decimal` and database numeric types for monetary calculations.
- Keep authoritative calculations in deterministic backend services.
- Derive the authenticated user identity from validated authentication context.
- Enforce role permissions and resource ownership on the backend.
- Validate invoice, payment, dispute, and refund state transitions.
- Use database transactions and row-level locks for sensitive operations.
- Prevent duplicate or invalid financial operations through backend validation.
- Treat user prompts and retrieved documents as untrusted input.
- Validate AI outputs before using them in downstream workflow steps.
- Require explicit authorization and human approval for sensitive financial actions.
- Do not allow an LLM to directly execute arbitrary SQL or bypass service-layer controls.

---

## Testing

The backend uses Pytest and HTTPX for automated testing.

At the latest documented multi-agent foundation milestone:

- **322 backend tests passed.**
- Agent state, intent classification, input guardrails, output guardrails, and supervisor foundation have dedicated tests.

Run the backend test suite from the `backend` directory:

```bash
pytest
```

The test count will change as new features and tests are added. Run the suite against your current checkout to verify its present status.

---

## Development Roadmap

### Completed

- [x] Backend and frontend project foundations.
- [x] PostgreSQL integration and Alembic migrations.
- [x] JWT authentication and session management.
- [x] Role-based access control.
- [x] Customer management.
- [x] Invoice management.
- [x] Payment management.
- [x] Dispute management.
- [x] Refund management.
- [x] Notification backend and in-app notification experience.
- [x] Customer portal APIs and frontend integration.
- [x] RAG ingestion and retrieval foundation.
- [x] Semantic and full-text hybrid retrieval.
- [x] Reciprocal Rank Fusion and Gemini reranking.
- [x] Shared multi-agent state.
- [x] Input guardrails and intent classification.
- [x] Output structure guardrails.
- [x] Initial LangGraph supervisor input and planning workflow.

### In progress / next

- [ ] Payment Verification Agent.
- [ ] Connect specialized agents to the supervisor graph.
- [ ] Policy Research Agent using the existing RAG pipeline.
- [ ] Billing Analyst Agent.
- [ ] Dispute Resolution Agent.
- [ ] Refund Agent and controlled action workflow.
- [ ] Notification Agent integration.
- [ ] Human-in-the-loop approval and resumable workflows.
- [ ] Evidence provenance and authorization checks across agent tools.
- [ ] Langfuse tracing, monitoring, and evaluation.
- [ ] End-to-end AI workflow tests.

### Later enhancements

- [ ] Broader agent evaluation and regression datasets.
- [ ] Billing anomaly detection and analytics.
- [ ] Production deployment and Docker configuration.
- [ ] Multi-tenant SaaS architecture.
- [ ] External payment gateway integration, if required.

SMTP provider configuration and real email delivery verification are currently deferred. Customer self-payment is also deferred.

---

## Author

**Siva Prabu**  
Python Full Stack Developer | AI & Agentic AI Enthusiast

GitHub: [sivaprabu-k](https://github.com/sivaprabu-k)

---

## License

This project is currently intended for learning, demonstration, and portfolio purposes. A formal open-source license can be added before public distribution.
