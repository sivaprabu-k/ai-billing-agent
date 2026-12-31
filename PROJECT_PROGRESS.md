# PROJECT PROGRESS
## Autonomous AI Billing & Dispute Resolution System

**Project Status:** In Development  
**Primary Development Focus:** Multi-Agent System  
**Integration Branch:** `dev`  
**Latest Completed Feature:** Human-in-the-Loop (HITL) Approval Workflow
**Current Development Branch:** `feature/human-in-the-loop`

**Current Development Direction:** The shared LangGraph state, Gemini-powered intent classifier, input/output guardrails, Payment Verification Agent, Policy Research Agent, and Billing Analyst Agent have been implemented and merged into `dev`. The Supervisor now routes general billing requests to the Billing Analyst, billing investigations through payment verification, policy research, and billing analysis, and dispute investigations through dispute context, policy research, billing analysis, and dispute resolution. The dispute resolution workflow now includes a persistent human-approval pause and resume path using LangGraph checkpoints and PostgreSQL.

The Payment Verification Agent has been integrated with the Supervisor and existing payment services. Customer authentication, identity propagation, and customer-level payment ownership validation have been verified. The Policy Research Agent uses the existing hybrid RAG retrieval pipeline, including semantic and keyword retrieval, RRF fusion, and Gemini reranking. The Billing Analyst Agent reuses existing invoice, payment, and refund data services to produce financial summaries and structured evidence. Both general billing and billing-investigation workflows now reach the Billing Analyst before output validation.

The Dispute Context Agent and Dispute Resolution Agent were implemented and integrated into the Supervisor. The Human-in-the-Loop approval workflow has now been implemented on `feature/human-in-the-loop`, including persistent approval requests, reviewer decisions, and PostgreSQL-backed LangGraph pause/resume. The Dispute Context Agent retrieves authorized dispute information, associated invoice and payment records, and dispute history, then constructs structured evidence for downstream agents. The Dispute Resolution Agent consumes the available dispute context, payment verification, policy research, billing analysis, and shared evidence to generate structured, evidence-referenced recommendations. It supports resolution, rejection, manual review, and requests for additional information. The dispute investigation workflow uses conditional routing based on the available dispute, invoice, and payment context. These agents remain read-only; sensitive dispute status changes remain protected by backend authorization and controlled business workflows.

**Latest Confirmed Backend Test Suite:** 395 passed.

**Deferred:** SMTP configuration and real email delivery verification. Customer self-payment is also deferred.

---

## 1. Project Overview

Building an autonomous AI-powered billing and dispute resolution platform using FastAPI, React, LangGraph, LangChain, Gemini, PostgreSQL, pgvector, and Langfuse.

The system investigates billing issues, retrieves relevant policies, analyzes invoice and payment discrepancies, recommends resolutions, and manages financial approval workflows.

The initial release is designed as a single-company application with internal user roles and a separate customer portal. Multi-tenant SaaS support is a possible future enhancement.

The AI system uses a Supervisor Agent to coordinate specialized agents for payment verification, policy research, billing analysis, dispute resolution, refunds, and notifications.

Financial operations must remain protected by backend authorization, transaction safety, idempotency, audit logging, and human approval where required.

---

## 2. Technology Stack

| Layer | Technology | Status |
|---|---|---|
| Frontend | React + TypeScript | Implemented |
| Build Tool | Vite | Configured |
| Styling | Tailwind CSS v4 | Configured |
| Icons | Lucide React | Installed |
| Charts | Recharts | Installed |
| Routing | React Router / History API | Integrated |
| HTTP Client | Axios | Integrated |
| Backend | FastAPI | Implemented |
| Database | PostgreSQL 17 | Connected |
| ORM | SQLAlchemy | Configured |
| Migrations | Alembic | Initialized |
| Authentication | JWT | Implemented |
| Authorization | Role-Based Access Control | Implemented |
| Password Security | Argon2 | Implemented |
| Testing | Pytest | Configured |
| Coverage | Pytest-Cov | Configured |
| HTTP Testing | HTTPX | Installed |
| AI Model | Gemini | Integrated |
| AI Framework | LangChain | Available |
| Orchestration | LangGraph 1.2.24 | Supervisor, specialized agents, and persistent human-approval workflow integrated |
| Vector Search | pgvector | Integrated |
| Observability | Langfuse | Planned |
| Email Notifications | Python SMTP libraries | Implemented; provider configuration deferred |

---

## 3. Completed Work

### Backend

**Project Setup and Infrastructure**
- [x] Backend project structure and FastAPI application.
- [x] Database connection configuration.
- [x] SQLAlchemy Base and TimestampMixin.
- [x] Global response format and exception handlers.
- [x] CORS configuration and API router integration.
- [x] Swagger API verification.
- [x] Alembic initialization and database migrations.

**Authentication and User Management**
- [x] User model and session model.
- [x] Password hashing with Argon2.
- [x] JWT access and refresh token generation.
- [x] Login, refresh, logout, and change password APIs.
- [x] Current user profile and update APIs.
- [x] User account deactivation.
- [x] Authentication dependencies and session validation.

**Role-Based Access Control**
- [x] Admin, Billing Staff, and Support Staff roles.
- [x] Role models, schemas, services, and migration.
- [x] Role-based authorization dependencies.
- [x] Admin-only user management.
- [x] Role assignment and user deactivation.
- [x] Protection against deactivating the last active Admin.
- [x] Disabled public staff self-registration.
- [x] RBAC testing.

**Customer Management**
- [x] Customer model and database migration.
- [x] Customer CRUD APIs.
- [x] Search, filtering, and pagination.
- [x] Customer endpoint RBAC integration.
- [x] Customer API testing for all three staff roles.

**Invoice Management**
- [x] Invoice and invoice item models and migrations.
- [x] Invoice schemas, services, and APIs.
- [x] Invoice creation, listing, retrieval, and update.
- [x] Invoice item management.
- [x] Subtotal, tax, and total calculations.
- [x] Decimal-based financial calculations.
- [x] Draft invoice validation.
- [x] Draft-only update and deletion.
- [x] Invoice issuance API.
- [x] Row locking during invoice issuance.
- [x] Issued invoice modification protection.
- [x] Invoice RBAC and API testing.

**Payment Management**
- [x] Payment model and database migration.
- [x] Payment-to-invoice relationship.
- [x] Payment schemas, services, and APIs.
- [x] Payment recording, listing, and retrieval.
- [x] Invoice payment history and summary APIs.
- [x] Partial and full payment support.
- [x] Overpayment validation.
- [x] Automatic invoice status updates.
- [x] Row locking to prevent concurrent overpayments.
- [x] Duplicate payment reference validation.
- [x] Immutable payment history.
- [x] Payment RBAC and API testing.
- [x] Payment frontend integration and manual verification.
- [x] Payment Management feature merged into `dev`.

**Dispute Management**
- [x] Dispute and dispute history models and migrations.
- [x] Dispute schemas, services, and APIs.
- [x] Invoice-related and payment-related disputes.
- [x] Validation when both invoice and payment are provided.
- [x] Dispute workflow: Open → Under Review → Resolved / Rejected.
- [x] Dispute comments and audit history.
- [x] Database row locking.
- [x] Role-based dispute permissions.
- [x] Support Staff read/create/comment permissions.
- [x] Dispute API testing.
- [x] Dispute frontend integration and manual verification.
- [x] Dispute Management feature merged into `dev`.

**Notification Management**
- [x] Notification model and migration.
- [x] Notification schemas and service layer.
- [x] Email service using Python SMTP libraries.
- [x] Notification creation and persistence.
- [x] Pending, Sent, and Failed statuses.
- [x] Retry handling and maximum retry limit.
- [x] Notification APIs, search, filtering, and pagination.
- [x] Invoice, payment, and dispute notification integrations.
- [x] Notification failures do not roll back primary business transactions.
- [x] Role-based notification permissions.
- [x] Notification backend and frontend merged into `dev`.
- [ ] SMTP provider configuration and actual email delivery verification — deferred.

**Refund Management**
- [x] Refund model and database migration.
- [x] Refund-to-payment relationship.
- [x] Full and partial refund support.
- [x] Multiple partial refunds against one payment.
- [x] Refund amount and available-balance validation.
- [x] Pending and Successful refunds reserve refundable balance.
- [x] Failed refunds release reserved balance.
- [x] Database row locking and transaction safety.
- [x] Preserve original payment records.
- [x] Recalculate invoice net paid and outstanding balance after successful refunds.
- [x] Refund creation, listing, retrieval, history, and status update APIs.
- [x] Refund RBAC.
- [x] Refund backend tests: 36 passed.
- [x] Refund frontend implementation and manual verification.

### Initial Multi-Agent Foundation

**Status:** Supervisor foundation and specialized agent workflows implemented. Human-in-the-Loop approval workflow implemented on `feature/human-in-the-loop`.

- [x] Shared LangGraph `AgentState`.
- [x] Typed agent results, evidence, errors, workflow status, and approval fields.
- [x] Gemini-powered intent classifier.
- [x] Intent categories: `general_billing`, `billing_investigation`, `dispute_investigation`, and `out_of_scope`.
- [x] Input guardrails for prompt injection, credential extraction, system introspection, SQL manipulation, bulk data extraction, and PII harvesting.
- [x] Fail-closed behavior when intent classification fails.
- [x] Output guardrails for response structure, workflow status, and evidence structure.
- [x] Initial Supervisor input, deterministic planning, and output-validation nodes.
- [x] Initial LangGraph StateGraph with conditional routing.
- [x] Unit tests for shared state, intent classification, guardrails, Supervisor nodes, and graph execution.
- [x] Full backend suite passed after initial Supervisor implementation: **322 passed**.
- [x] Payment Verification Agent integrated with the Supervisor.
- [x] Payment Verification Agent uses existing payment business services.
- [x] Customer identity propagated through authentication, endpoint, agent service, and shared state.
- [x] Customer-level payment ownership validation.
- [x] Own-customer payment access manually verified.
- [x] Cross-customer payment access manually verified as blocked.
- [x] Payment Verification Agent feature pushed and merged into `dev`.
- [x] Policy Research Agent implemented using the existing hybrid RAG retrieval and reranking pipeline.
- [x] Policy Research Agent registered and integrated into the Supervisor workflow after successful payment verification.
- [x] Policy retrieval evidence and structured agent results added to the shared workflow state.
- [x] Policy Research Agent and Supervisor integration tests added; full backend suite: **355 passed**.
- [x] Implement and integrate the Billing Analyst Agent for general billing and billing-investigation workflows.
- [x] Complete Supervisor routing and output-validation paths for the implemented agent workflows.
- [x] Added `dispute_investigation` intent classification and Supervisor planning.
- [x] Implemented the Dispute Context Agent with staff/customer access validation.
- [x] Retrieved dispute, associated invoice/payment, and dispute history context as structured evidence.
- [x] Implemented the read-only Dispute Resolution Agent with evidence-referenced recommendations.
- [x] Added recommendation validation and manual-review fallback when invoice context is unavailable.
- [x] Integrated dispute investigation routing and conditional agent execution into the Supervisor.
- [x] Added Dispute Context Agent and Dispute Resolution Agent tests.
- [x] Full backend suite after dispute agent implementation and Supervisor integration: **390 passed**.
- [ ] Add trusted evidence provenance and ownership checks beyond structural validation.
- [x] Implement persistent human-in-the-loop approval workflow using PostgreSQL-backed LangGraph checkpoints.
- [x] Add approval request persistence, reviewer decisions, and workflow resume handling.
- [x] Add human-approval API endpoints with role-based decision permissions.
- [x] Add HITL unit and API integration tests: 5 passed.
- [ ] Implement remaining specialized agents.

### RAG Implementation

**Status:** Core RAG pipeline and reranking implementation completed and merged into `dev`.

- [x] PDF and DOCX document extraction.
- [x] Text cleaning and chunking.
- [x] Chunk overlap support.
- [x] Gemini embeddings integration.
- [x] PostgreSQL pgvector integration.
- [x] Semantic retrieval.
- [x] Full-text retrieval.
- [x] Hybrid retrieval.
- [x] Reciprocal Rank Fusion (RRF).
- [x] Metadata-aware retrieval.
- [x] Gemini 2.5 Flash chunk reranking.
- [x] Reranking integrated with hybrid retrieval.
- [x] RAG-related tests.
- [x] RAG reranking feature merged into `dev`.
- [x] Integrate hybrid RAG retrieval and Gemini reranking into the Policy Research Agent.
- [ ] Verify policy citation behavior and evidence provenance for agent responses.
- [ ] Evaluate retrieval quality using representative billing-policy questions.

### Frontend

**Frontend Foundation**
- [x] React + TypeScript + Vite.
- [x] Tailwind CSS v4.
- [x] Lucide React and Recharts.
- [x] React Router and URL navigation.
- [x] Axios API client.
- [x] Dark dashboard theme.
- [x] Authentication context and session management.
- [x] JWT authorization.
- [x] Automatic access-token refresh.
- [x] Shared refresh promise for concurrent 401 responses.
- [x] Session expiration handling.

**Staff Management UI**
- [x] Customer management page and CRUD workflows.
- [x] Invoice management page and invoice item workflows.
- [x] Payment management page and recording workflows.
- [x] Dispute management page and resolution workflows.
- [x] Refund management page and status workflows.
- [x] Search, filtering, pagination, and role-based UI actions.
- [x] Frontend production build and manual workflow verification.

**Notification Frontend**
- [x] Notification TypeScript interfaces and API integration.
- [x] Header notification bell and dropdown.
- [x] Recent notification display.
- [x] Delivery status and failure details.
- [x] Retry Email functionality.
- [x] Role-based retry visibility.
- [x] Open Email functionality using a prefilled `mailto:` draft.
- [x] Loading, error, and empty states.
- [x] Frontend production build verification.
- [x] Notification frontend merged into `dev`.

### Customer Portal

**Status:** Core backend APIs and frontend login/dashboard implemented and manually verified.

**Customer Authentication**
- [x] Customer registration and email verification APIs.
- [x] Customer login, refresh, and logout APIs.
- [x] Separate customer session and authentication validation.
- [x] Customer profile API.
- [x] Staff/customer authentication separation.
- [x] Customer login and registration frontend.
- [x] Separate customer Axios API client.
- [x] Customer authentication context.
- [x] Customer login manually verified.

**Customer Dashboard and Read APIs**
- [x] Customer dashboard API.
- [x] Customer invoice list and detail APIs.
- [x] Customer payment list and detail APIs.
- [x] Customer refund list and detail APIs.
- [x] Customer dispute list and detail APIs.
- [x] Customer notification list and detail APIs.
- [x] Customer-level ownership filtering.
- [x] Manual Swagger verification and cross-customer ownership checks.
- [x] Customer dashboard frontend.
- [x] Invoice and payment summary cards.
- [x] Recent invoice and payment sections.
- [x] Customer portal layout and navigation.
- [x] Customer frontend production build verification.

**Deferred / Future Customer Portal Work**
- [ ] Dedicated automated customer portal API tests.
- [ ] Invoice PDF download.
- [ ] Customer notification preferences.
- [ ] Customer portal automated frontend testing.
- [ ] Online payment integration.
- [ ] Customer self-payment workflow.

---

## 4. Backend Testing

**Test Infrastructure**
- [x] Pytest configuration and setup.
- [x] Pytest-Cov integration.
- [x] HTTPX integration.
- [x] Separate PostgreSQL test database.
- [x] Test database setup and teardown.
- [x] Database session fixtures.
- [x] FastAPI dependency overrides.
- [x] Test users and role fixtures.
- [x] Authentication fixtures for Admin, Billing Staff, and Support Staff.

**Previously Confirmed Test Results**

| Module / Milestone | Test Cases | Result |
|---|---:|---|
| Application Setup | 3 | Passed |
| Authentication | 12 | Passed |
| User Management & RBAC | 9 | Passed |
| Customer Management | 20 | Passed |
| Invoice Management | 49 | Passed |
| Payment Management | 23 | Passed |
| Dispute Management | 37 | Passed |
| Refund Management | 36 | Passed |
| Full suite after Refund Management | 210 | 210 passed |
| Full suite after RAG reranking | 258 | 258 passed |
| Full suite after initial Supervisor implementation | 322 | 322 passed |
| Full suite after Policy Research Agent and Supervisor integration | 355 | 355 passed |
| Billing Analyst Agent and Supervisor integration | 29 focused tests | Passed |
| Full suite after Billing Analyst Agent integration | 366 | 366 passed |
| Dispute Context Agent | 10 | 10 passed |
| Dispute Resolution Agent | 14 | 14 passed |
| Full suite after Dispute Resolution Agent and Supervisor integration | 390 | 390 passed |
| Human-in-the-Loop approval workflow tests | 5 | 5 passed |
| Full suite after Human-in-the-Loop integration | 395 | 395 passed |

**Latest confirmed result:** The full backend suite passed with **395 tests** after Human-in-the-Loop approval workflow integration on `feature/human-in-the-loop`.

**Important Test Scenarios**
- [x] Authentication and token lifecycle.
- [x] User management and role assignment.
- [x] Customer CRUD and permissions.
- [x] Invoice calculations and status validation.
- [x] Payment recording and overpayment prevention.
- [x] Dispute creation, status transitions, comments, and history.
- [x] Refund business rules and transaction safety.
- [x] RAG pipeline and reranking tests.
- [x] Payment Verification Agent: own-payment access.
- [x] Payment Verification Agent: cross-customer access blocked.
- [x] Policy Research Agent retrieval, empty-result, validation, and failure-handling tests.
- [x] Supervisor routing tests for successful payment verification, authorization blocking, and policy retrieval failure.
- [x] Billing Analyst service and agent tests covering financial summaries, status breakdowns, customer ownership, and read-only behavior.
- [x] Supervisor tests for general billing and full billing-investigation routing through Billing Analyst.
- [x] Dispute Context Agent tests for access validation, dispute context retrieval, history evidence, and read-only behavior.
- [x] Dispute Resolution Agent tests for recommendation validation, evidence references, dependency validation, and read-only behavior.
- [ ] Expand trusted evidence provenance and tool authorization tests.
- [x] Human-in-the-Loop approval pause/resume unit tests for approve, reject, and request-changes decisions.
- [x] API integration test for approval request creation, HTTP 202 pause response, reviewer decision, and workflow resumption.
- [ ] Dedicated customer portal automated tests.
- [ ] RAG retrieval evaluation.
- [ ] End-to-end billing and agent workflow tests.

**Full Test Suite Command**

```powershell
python -m pytest --cov=app --cov-report=term-missing
```

---

## 5. Development Phases

### Phase 1: Frontend Foundation and Dashboard

- [x] Frontend project setup and design system.
- [x] Dashboard UI foundation.
- [x] Customer management page.
- [x] Invoice management page.
- [x] Payment management page.
- [x] Dispute management page.
- [x] Refund management page.
- [x] Main-page URL navigation.
- [ ] Remaining dashboard analytics and responsive UI enhancements.

### Phase 1.5: Backend Testing and Validation

- [x] Isolated PostgreSQL test database.
- [x] Pytest and coverage configuration.
- [x] Application, authentication, RBAC, and billing API tests.
- [x] Confirmed 210 passing tests after Refund Management.
- [x] Confirmed 258 passing tests after RAG reranking.
- [x] Confirmed 322 passing tests after initial Supervisor implementation.
- [x] Run the full backend suite on the Billing Analyst feature branch before merging: **366 passed**.
- [x] Run the full backend suite after Dispute Resolution Agent implementation and Supervisor integration: **390 passed**.
- [x] Run the full backend suite after Human-in-the-Loop integration: **395 passed**.
- [ ] Refresh and document overall backend coverage.
- [ ] Add dedicated customer portal automated tests.
- [ ] Add agent workflow and tool authorization tests.

### Phase 2: Core Billing Module

**Invoice Management**
- [x] Models, schemas, services, and endpoints.
- [x] Invoice item management.
- [x] Billing calculations and status management.
- [x] Invoice issuance workflow.
- [x] Frontend integration.

**Payment Management**
- [x] Models, schemas, services, and endpoints.
- [x] Payment recording and allocation.
- [x] Partial and full payment handling.
- [x] Invoice status updates.
- [x] Validation and transaction safety.
- [x] Frontend integration and verification.

**Dispute Management**
- [x] Models, schemas, services, and endpoints.
- [x] Dispute status workflow.
- [x] Comments and history.
- [x] RBAC and API testing.
- [x] Frontend integration and verification.

### Phase 3: Notification Management

**Status:** Implementation completed and merged into `dev`.

- [x] Notification model, schemas, and service layer.
- [x] Email service implementation.
- [x] Notification delivery status tracking.
- [x] Notification retry handling.
- [x] Invoice, payment, and dispute event integrations.
- [x] Notification APIs and RBAC.
- [x] Header notification dropdown.
- [x] Retry Email functionality.
- [x] Frontend build and manual verification.

**Pending Configuration — On Hold**
- [ ] Configure SMTP provider credentials.
- [ ] Verify actual email delivery.
- [ ] Verify delivery and retry behavior with a configured provider.

### Phase 4: Refund Management

**Status:** Backend and frontend implementation completed.

**Refund Processing Approach:** Manual refund processing. The application tracks refund records and statuses; actual money transfers are performed externally by authorized staff.

**Refund Status Lifecycle**

`Pending → Successful`

`Pending → Failed`

- [x] Refund model and database migration.
- [x] Full and partial refund support.
- [x] Multiple partial refunds.
- [x] Refund balance validation.
- [x] Refund reservation and failed-refund release behavior.
- [x] Row locking and transaction safety.
- [x] Refund APIs and RBAC.
- [x] Invoice net-paid calculations.
- [x] Refund backend tests.
- [x] Refund frontend implementation and manual verification.
- [ ] Refund created notification.
- [ ] Refund successful notification.
- [ ] Refund failed notification.

### Phase 5: Customer Portal

**Status:** Core backend and frontend implemented; additional work deferred.

- [x] Separate customer authentication and session management.
- [x] Customer registration and verification APIs.
- [x] Customer login, refresh, and logout APIs.
- [x] Customer dashboard API.
- [x] Customer invoice, payment, refund, dispute, and notification read APIs.
- [x] Customer-level ownership filtering.
- [x] Customer login and registration frontend.
- [x] Customer dashboard frontend.
- [x] Manual API and UI verification.
- [ ] Dedicated automated customer portal API tests.
- [ ] Invoice PDF download.
- [ ] Customer notification preferences.
- [ ] Customer portal automated frontend testing.
- [ ] Online customer payment integration.

SMTP configuration and actual email verification remain on hold.

### Phase 6: RAG Implementation

**Status:** Core pipeline and reranking implementation merged into `dev`.

- [x] Billing policy document ingestion.
- [x] PDF and DOCX extraction.
- [x] Text cleaning and chunking.
- [x] Gemini embeddings.
- [x] PostgreSQL pgvector.
- [x] Semantic and full-text retrieval.
- [x] Hybrid retrieval.
- [x] Metadata-aware retrieval.
- [x] Reciprocal Rank Fusion.
- [x] Gemini 2.5 Flash chunk reranking.
- [x] RAG tests.
- [x] RAG reranking merged into `dev`.
- [ ] Verify policy citation behavior for agent responses.
- [ ] Evaluate retrieval quality using representative policy questions.
- [x] Integrate RAG retrieval into the Policy Research Agent.

### Phase 7: Multi-Agent Development

**Status:** Supervisor and specialized agents implemented. Human-in-the-Loop approval workflow implemented on `feature/human-in-the-loop`; full backend suite: **395 passed**.

**Previous Completed Milestone — Payment Verification Agent**
- [x] Payment Verification Agent implemented.
- [x] Existing payment services reused for payment and invoice verification.
- [x] Integrated with Supervisor workflow.
- [x] Customer authentication and identity propagation.
- [x] Customer-level payment ownership validation.
- [x] Own-payment verification manually tested.
- [x] Cross-customer payment access manually tested and blocked.
- [x] Feature pushed and merged into `dev`.

**Policy Research Agent**
- [x] Reused the existing hybrid RAG retrieval pipeline.
- [x] Used semantic retrieval and PostgreSQL full-text keyword retrieval.
- [x] Applied Reciprocal Rank Fusion and Gemini reranking through the existing retrieval service.
- [x] Converted retrieved policy chunks into structured agent results and shared policy evidence.
- [x] Added handling for empty results, invalid queries, database errors, and runtime failures.
- [x] Integrated policy research after successful payment verification in the Supervisor.
- [x] Skipped policy research when payment verification failed or blocked the request.
- [x] Added six Policy Research Agent tests and Supervisor integration/failure-routing tests.
- [x] Feature merged into `dev`; **355 backend tests passed** on the feature branch.

**Billing Analyst Agent**
- [x] Implemented a billing analysis service using existing invoice, payment, and refund records and net-paid calculations.
- [x] Added payment/refund status breakdowns, gross successful payments, successful and pending refunds, net paid, and outstanding balance.
- [x] Added staff-role validation and customer invoice-ownership validation.
- [x] Kept analysis read-only and returned structured agent results and evidence.
- [x] Integrated Billing Analyst into the general-billing and billing-investigation Supervisor plans.
- [x] Added five billing analysis service tests and six Billing Analyst agent tests.
- [x] Added Supervisor routing coverage; **29 focused tests passed** and the full backend suite passed: **366 passed**.
- [x] Feature merged into `dev` through PR #28; merge commit `f63181f`.

**Dispute Context Agent**
- [x] Implemented dispute context retrieval using existing dispute services.
- [x] Added staff-role and customer ownership validation.
- [x] Retrieved associated dispute, invoice, payment, and dispute history information.
- [x] Added payment-only dispute context resolution and invoice/payment consistency checks.
- [x] Converted retrieved information into structured dispute, invoice, payment, and history evidence.
- [x] Kept context retrieval read-only without changing dispute records or history.
- [x] Added 10 Dispute Context Agent tests.

**Dispute Resolution Agent**
- [x] Implemented a read-only resolution recommendation agent using Gemini 2.5 Flash.
- [x] Consumed dispute context, policy research, payment verification, billing analysis, and shared evidence.
- [x] Added supported recommendations: resolve, reject, requires manual review, and request more information.
- [x] Validated required upstream agent results and recommendation structure.
- [x] Validated confidence values and evidence references against supplied evidence.
- [x] Added a manual-review fallback when invoice context is unavailable.
- [x] Kept dispute status changes and financial operations outside the LLM agent.
- [x] Added 14 Dispute Resolution Agent tests.
- [x] Integrated dispute investigation planning and conditional routing into the Supervisor.
- [x] Added `dispute_investigation` intent classification.
- [x] Full backend suite after implementation and integration: **390 passed**.
- [x] Persistent Human-in-the-Loop approval workflow integrated with the Supervisor.
- [x] PostgreSQL-backed LangGraph checkpointing and workflow pause/resume.
- [x] Approval decision handling for approve, reject, and request changes.
- [x] Approval API integration test verifies request creation, HTTP 202 pause, decision persistence, and workflow resumption.
- [x] Full backend suite after HITL integration: **395 passed**.
- [ ] Strengthen evidence provenance and factual entailment validation.
- [x] Implement persistent human-in-the-loop approval requests and LangGraph pause/resume.
- [x] Add approval APIs, reviewer identity, decision persistence, and role-based decision permissions.
- [x] Verify approve, reject, and request-changes paths; verify the dispute remains unchanged after approval.
- [ ] Implement authorized dispute action execution after approval.

**Planned Agents**

| Agent | Responsibility | Status |
|---|---|---|
| Supervisor Agent | Understand requests, validate input, plan work, and coordinate agents | General billing, billing investigation, and dispute investigation workflows implemented |
| Payment Verification Agent | Inspect payment records and verify payment-related claims | Implemented and merged |
| Policy Research Agent | Retrieve, rerank, and provide relevant billing-policy evidence | Implemented and merged |
| Billing Analyst Agent | Analyze invoice totals, payments, refunds, and discrepancies | Implemented and merged |
| Dispute Context Agent | Retrieve authorized dispute, invoice, payment, and history context | Implemented |
| Dispute Resolution Agent | Investigate disputes and recommend evidence-based resolutions | Implemented |
| Refund Agent | Assess refund eligibility and prepare recommendations for approval | Planned |
| Notification Agent | Prepare and trigger authorized notification workflows | Planned |

**Shared State and Orchestration**
- [x] Shared `AgentState`, `AgentError`, `AgentResult`, and `Evidence`.
- [x] Typed state fields and structured agent outputs.
- [x] Intent-based planning.
- [x] Input and output guardrails.
- [x] Initial Supervisor workflow and conditional routing.
- [x] Payment Verification Agent connected to the Supervisor.
- [x] Policy Research Agent connected after successful payment verification.
- [x] Output guardrail validation runs after Billing Analyst execution in the implemented workflows.
- [x] Complete Supervisor routing for general billing and billing-investigation plans through Billing Analyst.
- [x] Run output guardrail validation after the implemented specialized-agent workflows.
- [x] Added dispute investigation planning and conditional routing.
- [x] Added Dispute Context and Dispute Resolution nodes to the Supervisor workflow.
- [x] Added conditional execution based on available invoice and payment context.
- [ ] Complete remaining agent input/output contracts.
- [ ] Add workflow completion and escalation paths.
- [ ] Add recursion and execution limits.

**Agent Tools and Business Integration**
- [x] Payment verification using existing payment services.
- [x] Customer ownership enforcement for payment verification.
- [x] Integrate policy retrieval and reranking through the Policy Research Agent.
- [x] Integrate billing analysis tools through the existing billing analysis service.
- [x] Integrate dispute context retrieval using existing dispute services.
- [x] Integrate dispute resolution recommendations using shared agent evidence.
- [ ] Integrate refund assessment tools.
- [ ] Integrate notification tools.
- [ ] Reuse existing business services instead of duplicating financial logic.

**Safety and Reliability**
- [x] Authentication before agent execution.
- [x] Customer-level ownership validation in payment verification.
- [x] Staff-role and customer ownership validation in dispute context retrieval.
- [x] Input and output guardrails.
- [x] Read-only dispute context and resolution agents.
- [x] Validate dispute resolution recommendations and evidence references.
- [ ] Add trusted evidence provenance and factual entailment validation.
- [ ] Enforce backend authorization for every protected tool.
- [ ] Add retry and timeout handling.
- [ ] Handle unavailable tools and services safely.
- [ ] Add idempotency for operations that may be retried.
- [ ] Prevent agents from independently executing unauthorized financial actions.
- [x] Add persistent human approval for dispute resolution recommendations.
- [x] Persist reviewer identity, role, decision, comment, and decision timestamp.
- [x] Resume the paused workflow using the persisted approval decision.
- [ ] Add approval-gated execution for sensitive financial operations.
- [ ] Preserve audit history and execution context.

### Phase 8: Financial Approval and Transaction Workflows

- [x] Generate evidence-based dispute resolution recommendations.
- [x] Persistent human-in-the-loop approval request and decision workflow.
- [x] PostgreSQL-backed LangGraph checkpointing and workflow pause/resume.
- [x] Approval API with Admin/Billing Staff decision permissions.
- [x] Unit and API integration coverage: 5 tests passed.
- [ ] Approval-gated execution of dispute mutations and other financial actions.
- [ ] Credit approval workflow.
- [ ] Refund execution safeguards.
- [ ] Credit transaction management.
- [ ] Financial validation.
- [ ] Idempotency and transaction safety.
- [ ] Audit logging.
- [ ] Approval and rejection history.

**Important Design Principle:** AI agents may investigate, analyze, and recommend actions. Protected financial changes must be validated by backend business logic and authorized users. Refunds, credits, and other sensitive operations must not be executed solely on an LLM decision.

### Phase 9: Observability and Evaluation

- [ ] Langfuse integration.
- [ ] Agent tracing.
- [ ] LLM request and response monitoring.
- [ ] Token usage and cost tracking.
- [ ] Agent execution and latency monitoring.
- [ ] Agent performance evaluation.
- [ ] RAG retrieval evaluation.
- [ ] Error and failure monitoring.
- [ ] Workflow execution tracking.
- [ ] Evaluation datasets and regression tests.

### Phase 10: Credit Management and Additional Billing Features

**Credit Transaction Management**
- [ ] Credit account model.
- [ ] Credit transaction model.
- [ ] Credit balance tracking.
- [ ] Credit issuance and adjustment.
- [ ] Credit utilization.
- [ ] Credit history.
- [ ] Credit approval workflow.
- [ ] Credit transaction API testing.
- [ ] Credit management frontend.

**Subscription and Usage Management**
- [ ] Subscription plan management.
- [ ] Subscription models, schemas, services, and endpoints.
- [ ] Customer subscription management.
- [ ] Usage tracking.
- [ ] Usage-based billing.
- [ ] Recurring invoice generation.

### Phase 11: Testing and Deployment

- [x] Initial backend testing for application setup, authentication, users, and RBAC.
- [x] Customer, invoice, payment, dispute, and refund API testing.
- [x] Payment and dispute frontend manual verification.
- [x] Refund frontend manual verification.
- [x] Customer portal APIs manually verified, including ownership checks.
- [x] Customer login and dashboard manually verified.
- [x] RAG pipeline and reranking tests.
- [x] Payment Verification Agent own-customer and cross-customer authorization manually verified.
- [x] Dispute Context Agent and Dispute Resolution Agent tests.
- [x] Full backend suite passed after dispute agent and Supervisor integration: **390 passed**.
- [x] Human-in-the-Loop approval workflow unit and API integration tests: **5 passed**.
- [x] Full backend suite passed after HITL integration on `feature/human-in-the-loop`: **395 passed**.
- [ ] Dedicated customer portal API tests.
- [ ] Expand complete agent workflow testing.
- [ ] Agent tool authorization testing.
- [ ] RAG evaluation.
- [ ] Frontend automated testing.
- [ ] End-to-end testing.
- [ ] Docker configuration.
- [ ] CI/CD pipeline.
- [ ] Backend deployment.
- [ ] Frontend deployment.
- [ ] Production environment configuration.

---

## 6. Development Architecture

**Backend Architecture**

Models → Schemas → Services → API Endpoints

**AI Architecture**

User Request → Authentication and Authorization → Guardrails → Supervisor Agent → Specialized Agents → Tools and RAG → Human Approval (when required) → Validated Backend Action → Response

**Planned Agent Responsibilities**

| Agent | Responsibility |
|---|---|
| Supervisor Agent | Understand requests, validate input, plan work, route tasks, and coordinate agents |
| Payment Verification Agent | Inspect payment records and verify payment-related claims |
| Policy Research Agent | Retrieve, rerank, and cite relevant billing policies |
| Billing Analyst Agent | Analyze invoice totals, payments, refunds, and discrepancies |
| Dispute Context Agent | Retrieve authorized dispute, invoice, payment, and history context |
| Dispute Resolution Agent | Investigate disputes and recommend evidence-based resolutions |
| Refund Agent | Assess refund eligibility and prepare recommendations for approval |
| Notification Agent | Prepare and trigger authorized notification workflows |

**Data Layer**

PostgreSQL + SQLAlchemy + Alembic + pgvector

**Agent Orchestration**

LangGraph shared state, nodes, conditional edges, retries, and human-in-the-loop checkpoints.

**Observability**

Langfuse for agent tracing, LLM monitoring, cost tracking, and evaluation.

**Testing Architecture**

Pytest + FastAPI TestClient + HTTPX + Isolated PostgreSQL Test Database + Pytest-Cov

**Internal Frontend**

React + TypeScript + Tailwind CSS + Axios + Role-Based UI Permissions

**Customer Frontend**

Separate Customer Portal + Customer-Level Authorization + Shared Backend APIs

---

## 7. Current Development Priorities

1. Review the Human-in-the-Loop implementation and its integration with the Supervisor.
2. Verify modified and untracked files on `feature/human-in-the-loop`.
3. Confirm the latest full backend test result: **395 passed**.
4. Review the `PROJECT_PROGRESS.md` changes and ensure the implementation status is accurate.
5. Review migration, dependency, checkpointer, approval service, API, and test changes.
6. Verify staged changes and commit the completed Human-in-the-Loop workflow.
7. Push `feature/human-in-the-loop` and create a pull request into `dev`.
8. Merge the feature after review while preserving the feature branch.
9. Strengthen evidence provenance and factual entailment validation.
10. Implement approval-gated authorized dispute actions; approval currently does not mutate dispute records.
11. Implement the Refund Agent with strict authorization and human approval safeguards.
12. Integrate the Notification Agent with the existing notification service.
13. Add retries, timeouts, execution limits, and safe failure handling.
14. Integrate Langfuse and establish RAG/agent evaluation.
15. Keep SMTP configuration and real email delivery verification on hold until explicitly resumed.
16. Add dedicated automated customer portal API tests and remaining portal enhancements.
17. Implement refund notification events.
18. Implement credit management and subscription/usage tracking.
19. Complete end-to-end testing and deployment.

---

## 8. Current Project Status Summary

| Module | Backend | Frontend | Testing |
|---|---|---|---|
| Infrastructure | Completed | Completed | Completed |
| Authentication and RBAC | Completed | Completed | Existing tests passed |
| Customer Management | Completed | Completed | Existing tests passed |
| Invoice Management | Completed | Completed | Existing tests passed |
| Payment Management | Completed | Completed | Existing tests passed |
| Dispute Management | Completed | Completed | Existing tests passed |
| Notification Management | Completed | Completed | Included in previously confirmed suite |
| Refund Management | Completed | Completed | 36 refund tests passed; manual verification |
| Customer Portal | Core APIs implemented | Login and dashboard implemented | Manual verification; automated tests deferred |
| RAG | Hybrid retrieval and reranking implemented | — | RAG tests passed in previously confirmed suite |
| Supervisor | General billing, billing investigation, and dispute investigation routing integrated | — | 395-test full suite passed |
| Payment Verification Agent | Implemented and merged | — | Own-payment and cross-customer authorization verified |
| Policy Research Agent | Implemented and merged | — | Agent and Supervisor tests passed |
| Billing Analyst Agent | Implemented and merged | — | 11 focused tests; included in 395-test full suite |
| Dispute Context Agent | Implemented | — | 10 tests passed; included in 395-test full suite |
| Dispute Resolution Agent | Implemented | — | 14 tests passed; included in 395-test full suite |
| Refund Agent | Planned | — | Planned |
| Notification Agent | Planned | — | Planned |
| Financial Approval Workflow | Persistent HITL request/decision and resume implemented; authorized action execution pending | — | 5 HITL tests passed; included in 395-test full suite |
| Observability | Planned | — | Planned |
| Credit Management | Planned | Planned | Planned |
| Subscription Management | Planned | Planned | Planned |
| Deployment | Planned | Planned | Planned |

---

## 9. Important Development Decisions

**1. SMTP Is Deferred**

SMTP provider credentials and actual email delivery testing are intentionally on hold. Resume only when explicitly requested.

Keep SMTP credentials in environment variables. Never commit secrets to Git.

A notification marked `Sent` indicates that the SMTP server accepted the message; it does not guarantee inbox delivery.

**2. Customer Self-Payment Is Deferred**

The customer portal currently supports authentication and billing information access. Customer-initiated payment and payment gateway integration are postponed until after the multi-agent workflow.

Existing staff payment recording remains unchanged.

**3. Preserve Existing Financial Business Logic**

Agents must call existing backend services for protected billing operations. Do not duplicate payment, refund, invoice, or dispute business rules inside LLM prompts or agent nodes.

**4. Enforce Authorization Outside the LLM**

The backend must authenticate and authorize every protected tool call. An agent's decision or generated response is never sufficient authorization for a financial action.

Payment Verification Agent customer ownership checks have been manually verified for both authorized and unauthorized access. Dispute Context Agent also validates staff roles and customer ownership before retrieving dispute context.

**5. Use Human Approval for Sensitive Financial Actions**

Agents can investigate and recommend financial actions. Actual sensitive operations must pass backend validation and the required approval workflow.

The Dispute Resolution Agent produces recommendations, and persistent human approval is implemented. The workflow pauses for a reviewer decision and resumes after the decision is persisted. Approval does not automatically mutate the dispute or execute a financial action; authorized post-approval action handling remains future work.

**6. Preserve Transaction Safety**

Continue using database transactions, row locking where required, idempotency, and immutable financial records to prevent duplicate or inconsistent financial operations.

**7. Preserve Feature Branches**

Keep feature branches after merging into `dev`. Do not delete merged feature branches unless explicitly requested.

---

**Project Goal:** Build a production-oriented autonomous AI billing and dispute resolution platform demonstrating full-stack development, secure API design, transactional financial workflows, event-driven notifications, RAG, multi-agent orchestration, tool calling, human-in-the-loop approvals, automated testing, observability, and financial transaction safeguards.