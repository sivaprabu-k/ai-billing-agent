# PROJECT PROGRESS
## Autonomous AI Billing & Dispute Resolution System

**Project Status:** In Development

**Primary Development Focus:** Multi-Agent System

**Integration Branch:** `dev`

**Current Development Direction:** The shared agent state, intent classifier, input/output guardrails, and initial LangGraph Supervisor workflow have been implemented and merged into `dev`. The next implementation branch is `feature/payment-verification-agent`, to be created from the latest `dev`. Inspect the current Git branch and working-tree status before starting further changes.

**Deferred:** SMTP configuration and real email delivery verification. Customer self-payment is also deferred.

---

## 1. Project Overview

Building an autonomous AI-powered billing and dispute resolution platform using FastAPI, React, LangGraph, LangChain, Gemini, PostgreSQL, pgvector, and Langfuse.

The system investigates billing issues, retrieves relevant policies, analyzes invoice and payment discrepancies, recommends resolutions, and manages financial approval workflows.

The initial release is designed as a single-company application with internal user roles and a separate customer portal. Multi-tenant SaaS support is a possible future enhancement.

The AI system will use a Supervisor Agent to coordinate specialized agents for payment verification, policy research, billing analysis, dispute resolution, refunds, and notifications.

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
| AI Model | Gemini | Integrated for RAG reranking; further agent integration planned |
| AI Framework | LangChain | Available for AI development |
| Orchestration | LangGraph 1.2.24 | Initial Supervisor workflow implemented; specialized agents pending |
| Vector Search | pgvector | Integrated into RAG |
| Observability | Langfuse | Planned |
| Email Notifications | Python SMTP libraries | Implemented; provider configuration deferred |

---

## 3. Completed Work

### Backend

**Project Setup and Infrastructure**
- [x] Backend project structure.
- [x] FastAPI application setup.
- [x] Database connection configuration.
- [x] SQLAlchemy Base and TimestampMixin.
- [x] Global response format.
- [x] Global exception handlers.
- [x] CORS configuration.
- [x] API router integration.
- [x] Swagger API verification.
- [x] Alembic initialization.
- [x] Database migrations generated and applied.

**Authentication and User Management**
- [x] User model and session model.
- [x] Pydantic user and authentication schemas.
- [x] Password hashing with Argon2.
- [x] JWT access and refresh token generation.
- [x] User login API.
- [x] Refresh token API.
- [x] Logout API.
- [x] Change password API.
- [x] Current user profile API.
- [x] Update user profile API.
- [x] User account deactivation (soft deletion).
- [x] Authentication dependencies.
- [x] Session validation and token verification.

**Role-Based Access Control (RBAC)**
- [x] Role model and database migration.
- [x] Admin role.
- [x] Billing Staff role.
- [x] Support Staff role.
- [x] Role schemas and services.
- [x] Role-based authorization dependency.
- [x] Admin-only internal user creation.
- [x] Admin-only user listing and retrieval.
- [x] Admin user update and role assignment.
- [x] Admin user deactivation.
- [x] Self-account deactivation.
- [x] Protection against deactivating the last active Admin.
- [x] Disabled public self-registration.
- [x] Role-based authorization testing.

**Customer Management**
- [x] Customer model and database migration.
- [x] Customer schemas and service layer.
- [x] Customer creation, listing, retrieval, update, and deactivation APIs.
- [x] Pagination, search, and status filtering.
- [x] Customer endpoint RBAC integration.
- [x] Customer API testing for all three roles.

**Invoice Management**
- [x] Invoice and invoice item models and migrations.
- [x] Invoice schemas and service layer.
- [x] Invoice creation, listing, retrieval, and update APIs.
- [x] Invoice item creation, update, and deletion.
- [x] Automatic subtotal and tax calculations.
- [x] Decimal-based financial calculations and rounding.
- [x] Draft invoice validation.
- [x] Invoice deletion (Admin-only, Draft invoices only).
- [x] Invoice issuance API.
- [x] Invoice status transition from Draft to Issued.
- [x] Database row locking during invoice issuance.
- [x] Protection against modifying issued invoices.
- [x] Invoice endpoint RBAC integration.
- [x] Invoice API testing.

**Payment Management**
- [x] Payment model and database migration.
- [x] Payment-to-invoice relationship.
- [x] Payment schemas and service layer.
- [x] Payment recording, listing, and retrieval APIs.
- [x] Invoice payment history and summary APIs.
- [x] Multiple partial payment support.
- [x] Full payment handling.
- [x] Overpayment validation.
- [x] Payment status handling.
- [x] Automatic invoice status updates after successful payments.
- [x] Database row locking to prevent concurrent overpayments.
- [x] Duplicate payment reference validation.
- [x] Decimal-based financial calculations.
- [x] Immutable payment history (no update/delete endpoints).
- [x] Payment endpoint RBAC integration.
- [x] Payment API testing.
- [x] Payment frontend integration and manual verification.
- [x] Payment Management feature merged into `dev`.

**Dispute Management**
- [x] Dispute and dispute history models and migrations.
- [x] Dispute schemas and service layer.
- [x] Dispute creation, listing, retrieval, and status update APIs.
- [x] Invoice-related and payment-related dispute support.
- [x] Validation when both invoice and payment are provided.
- [x] Customer information derived from invoice/payment relationships.
- [x] Dispute status workflow: Open → Under Review → Resolved / Rejected.
- [x] Dispute resolution and rejection APIs.
- [x] Dispute comment functionality.
- [x] Dispute history and audit timeline.
- [x] User and role information in dispute history.
- [x] Database row locking for dispute operations.
- [x] Role-based dispute permissions.
- [x] Support Staff read/create/comment permissions.
- [x] Dispute API testing.
- [x] Dispute frontend integration and manual verification.
- [x] Dispute Management feature merged into `dev`.

**Notification Management**
- [x] Notification model and database migration.
- [x] Notification schemas and service layer.
- [x] Email service using Python SMTP libraries.
- [x] SMTP configuration settings added.
- [x] Notification creation and persistence.
- [x] Notification delivery status tracking.
- [x] Pending, Sent, and Failed notification statuses.
- [x] Notification retry handling and maximum retry limit.
- [x] Notification listing, retrieval, creation, and retry APIs.
- [x] Notification search, filtering, and pagination.
- [x] Invoice Issued notification integration.
- [x] Payment Successful notification integration.
- [x] Dispute creation notification integration.
- [x] Dispute status update notification integration.
- [x] Dispute resolution and rejection notification integration.
- [x] Notification errors do not roll back the primary business transaction.
- [x] Admin and Billing Staff notification creation and retry permissions.
- [x] Support Staff read-only notification access.
- [x] Notification backend merged into `dev`.

**Refund Management**
- [x] Refund model and database migration.
- [x] Refund-to-payment relationship.
- [x] Refund reference, reason, notes, amount, date, and status fields.
- [x] Only successful payments can be refunded.
- [x] Full and partial refund support.
- [x] Multiple partial refunds against one payment.
- [x] Refund amount must be greater than zero.
- [x] Pending and Successful refunds reserve refundable balance.
- [x] Failed refunds release reserved refundable balance.
- [x] Database row locking and transaction safety.
- [x] Preserve original payment records; no payment update/delete endpoints.
- [x] No physical deletion of refund records.
- [x] Invoice payment calculations account for successful refunds.
- [x] Recalculate invoice net paid and outstanding amounts after successful refunds.
- [x] Refund creation, listing, retrieval, payment history, and status update APIs.
- [x] Refund RBAC: Admin/Billing Staff create and update status; all roles can read.
- [x] Refund backend tests (36 passed).
- [x] Refund frontend page and workflows implemented.
- [x] Refund frontend manually verified, including status updates and invoice recalculation.

### Initial Multi-Agent Foundation

**Status:** Implemented and merged into `dev`. Specialized-agent execution remains pending.

- [x] Shared LangGraph `AgentState` with typed agent results, evidence, errors, workflow status, and approval fields.
- [x] Gemini-powered intent classifier using the existing Gemini client configuration.
- [x] Intent categories: `general_billing`, `billing_investigation`, and `out_of_scope`.
- [x] Input guardrails for prompt injection, credential extraction, system introspection, SQL manipulation, bulk data extraction, and PII harvesting.
- [x] Fail-closed behavior when intent classification fails.
- [x] Output guardrails for response structure, workflow status, and evidence structure.
- [x] Initial Supervisor input, deterministic planning, and output-validation nodes.
- [x] Initial LangGraph `StateGraph` with conditional routing for blocked and accepted requests.
- [x] Unit tests for shared state, intent classification, input/output guardrails, Supervisor nodes, and graph execution.
- [x] Full backend test suite passed after implementation: **322 passed**.
- [ ] Connect specialized agents and integrate the Supervisor output node after agent execution.
- [ ] Add trusted evidence provenance and ownership checks; structural validation alone does not establish evidence authenticity.

---

### Notification Frontend

- [x] Notification TypeScript interfaces.
- [x] Notification API service integration.
- [x] Header notification bell integration.
- [x] Notification dropdown.
- [x] Display recent notifications.
- [x] Notification type, subject, recipient, and message display.
- [x] Notification delivery status display.
- [x] Failed notification error display.
- [x] Retry Email functionality.
- [x] Role-based Retry Email visibility.
- [x] Open Email functionality using a prefilled `mailto:` draft.
- [x] Loading, error, and empty states.
- [x] Frontend production build verification.
- [x] Manual notification dropdown verification.
- [x] Notification frontend merged into `dev`.

### RAG Implementation

**Status:** RAG pipeline and reranking implementation completed and merged into `dev`.

- [x] RAG pipeline implementation.
- [x] PDF and DOCX document extraction.
- [x] Text cleaning and chunking.
- [x] Chunk overlap support.
- [x] Gemini embeddings integration.
- [x] PostgreSQL pgvector integration.
- [x] Semantic retrieval.
- [x] Full-text retrieval and hybrid retrieval.
- [x] Reciprocal Rank Fusion (RRF).
- [x] Metadata-aware retrieval.
- [x] Gemini 2.5 Flash chunk reranking.
- [x] Reranking integration with hybrid retrieval.
- [x] RAG-related tests.
- [x] RAG reranking feature merged into `dev`.

**Next RAG Work**
- [ ] Inspect the current RAG implementation and its available APIs/services.
- [ ] Verify retrieval outputs and policy citation structure.
- [ ] Evaluate retrieval quality using representative billing-policy questions.
- [ ] Integrate RAG retrieval into the Policy Research Agent.
- [ ] Add agent-level evaluation for policy-grounded responses.

---

## 4. Backend Testing

**Test Infrastructure**
- [x] Pytest configuration and setup.
- [x] Pytest-Cov integration.
- [x] HTTPX integration for API testing.
- [x] Separate PostgreSQL test database.
- [x] Test database setup and teardown.
- [x] Database session fixtures.
- [x] FastAPI dependency overrides for testing.
- [x] Test users and role fixtures.
- [x] Authentication fixtures for Admin, Billing Staff, and Support Staff.

**Previously Confirmed Test Results**

| Module | Test Cases | Result |
|---|---:|---|
| Application Setup | 3 | Passed |
| Authentication | 12 | Passed |
| User Management & RBAC | 9 | Passed |
| Customer Management | 20 | Passed |
| Invoice Management | 49 | Passed |
| Payment Management | 23 | Passed |
| Dispute Management | 37 | Passed |
| Refund Management | 36 | Passed |
| **Confirmed full-suite result after Refund Management** | **210** | **210 Passed** |
| **Confirmed full-suite result after RAG reranking work** | **258** | **258 Passed** |
| **Confirmed full-suite result after initial Supervisor and guardrail implementation** | **322** | **322 Passed** |

**Important Test Scenarios**
- [x] Authentication and token lifecycle.
- [x] User management and role assignment.
- [x] Customer CRUD operations and permissions.
- [x] Customer search, filtering, and pagination.
- [x] Invoice CRUD operations and financial calculations.
- [x] Invoice status validation and issuance.
- [x] Issued invoice modification protection.
- [x] Payment recording and validation.
- [x] Partial and full payment scenarios.
- [x] Overpayment prevention.
- [x] Duplicate payment reference validation.
- [x] Payment role-based access.
- [x] Dispute creation and validation.
- [x] Dispute status transitions.
- [x] Dispute resolution and rejection.
- [x] Dispute comments and history.
- [x] Dispute role-based access.
- [x] Refund business rules and transaction safety.
- [x] RAG pipeline and reranking tests.

**Full Test Suite Command**

```bash
python -m pytest --cov=app --cov-report=term-missing
```

**Testing Follow-ups**
- [ ] Run the full backend suite on the current integration branch.
- [ ] Refresh and document overall backend coverage.
- [ ] Add dedicated automated customer portal API tests.
- [ ] Add agent workflow and tool authorization tests.
- [ ] Add RAG retrieval and evaluation tests.
- [ ] Add end-to-end billing and agent workflow tests.

Note: 258 passing tests is the latest previously confirmed result after RAG reranking. It should not be treated as a freshly executed result for the current working tree.

---

## 5. Frontend

### Frontend Foundation

- [x] React + TypeScript project initialized.
- [x] Vite configuration.
- [x] Tailwind CSS v4 integration.
- [x] Lucide React installation.
- [x] Recharts installation.
- [x] React Router installation.
- [x] Axios API client configuration.
- [x] Dark dashboard theme configuration.
- [x] Authentication context and session management.
- [x] API authorization using JWT access tokens.
- [x] Automatic access-token refresh implementation.
- [x] Shared refresh promise to handle concurrent 401 responses.
- [x] Automatic retry of failed API requests after successful refresh.
- [x] Session expiration event handling when refresh fails.

### Authentication UI

- [x] Staff login page.
- [x] Login API integration.
- [x] Logout functionality.
- [x] Authenticated user state management.
- [x] Role information available to frontend components.
- [x] Authentication session storage.
- [x] Automatic access-token refresh integration.
- [x] Separate customer authentication context and API client.
- [ ] Verify automatic refresh using an actually expired access token.
- [ ] Verify concurrent 401 response handling.
- [ ] Verify invalid or expired refresh-token handling.

### Main Application Navigation

- [x] State-based main-page navigation.
- [x] URL-based main-page navigation using browser History API.
- [x] Direct navigation to supported main-page URLs.
- [x] Browser Back and Forward navigation using popstate.
- [x] Main-page path mapping.
- [x] Refunds route integration.
- [x] Customer portal route integration.
- [ ] Complete nested URL navigation for create and detail views.
- [ ] Synchronize pagination, search, and filters with query parameters.
- [ ] Verify refresh behavior on nested URLs.

### Staff Management Pages

**Customer Management UI**
- [x] Customer management page.
- [x] Customer statistics cards.
- [x] Customer search and status filtering.
- [x] Customer table.
- [x] Add Customer modal.
- [x] Customer API integration.
- [x] Customer creation and update.
- [x] Customer deactivation.
- [x] Customer role-based UI permissions.

**Invoice Management UI**
- [x] Invoice management page.
- [x] Invoice statistics cards.
- [x] Invoice search and status filtering.
- [x] Invoice table.
- [x] Invoice creation and editing interfaces.
- [x] Invoice details view.
- [x] Invoice API integration.
- [x] Invoice item management.
- [x] Invoice deletion.
- [x] Issue Invoice action and confirmation dialog.
- [x] Invoice status update after issuance.
- [x] Hide editing and deletion actions for issued invoices.
- [x] Customer selection through searchable customer API integration.
- [x] Frontend production build verification.

**Payment Management UI**
- [x] Payment management page.
- [x] Payment statistics cards.
- [x] Payment search and status filtering.
- [x] Payment table and server-side pagination.
- [x] Record Payment modal.
- [x] Invoice selection and outstanding balance display.
- [x] Payment amount validation.
- [x] Payment Details modal.
- [x] Payment API integration.
- [x] Payment list refresh after recording.
- [x] Role-based payment actions.
- [x] Support Staff read-only access.
- [x] Manual payment recording and partial payment verification.
- [x] Frontend production build verification.
- [x] Payment Management frontend merged into `dev`.

**Dispute Management UI**
- [x] Dispute management page.
- [x] Dispute statistics cards.
- [x] Dispute search and status filtering.
- [x] Dispute table and pagination.
- [x] Create Dispute modal.
- [x] Invoice and payment dispute creation.
- [x] Dispute details view.
- [x] Dispute status update interface.
- [x] Resolve and Reject Dispute workflows.
- [x] Add comment functionality.
- [x] Dispute history and audit timeline.
- [x] Customer and user information display.
- [x] Role-based dispute actions.
- [x] Support Staff read/create/comment permissions.
- [x] Manual frontend workflow verification.
- [x] Frontend production build verification.

**Refund Management UI**
- [x] Refund management page and statistics cards.
- [x] Refund search and status filtering.
- [x] Refund table and server-side pagination.
- [x] Create Refund modal with payment verification and available-balance validation.
- [x] Refund details modal.
- [x] Pending refund status update interface.
- [x] Role-based refund actions.
- [x] Support Staff read-only access.
- [x] Refund TypeScript interfaces and API service integration.
- [x] Refunds sidebar navigation and route integration.
- [x] Frontend production build verification.
- [x] Manual workflow verification.

### Customer Portal

**Status:** Core backend APIs and frontend login/dashboard implemented and manually verified. Additional portal features remain planned.

**Customer Authentication**
- [x] Customer registration API.
- [x] Email verification token generation and verification endpoint.
- [x] Customer login, access-token refresh, and logout APIs.
- [x] Separate customer session and authentication validation.
- [x] Customer profile API.
- [x] Staff/customer authentication separation.
- [x] Customer login and registration frontend.
- [x] Separate customer Axios API client.
- [x] Customer authentication context.
- [x] Customer login manually verified.

**Customer Dashboard and Read APIs**
- [x] Customer dashboard API with billing summary and recent activity.
- [x] Customer invoice list and detail APIs.
- [x] Customer payment list and detail APIs.
- [x] Customer refund list and detail APIs.
- [x] Customer dispute list and detail APIs.
- [x] Customer notification list and detail APIs.
- [x] Customer-level ownership filtering across resource APIs.
- [x] Manual Swagger verification of customer portal endpoints.
- [x] Cross-customer ownership checks.
- [x] Customer dashboard frontend.
- [x] Customer invoice and payment summary cards.
- [x] Recent invoice and payment sections.
- [x] Customer portal layout and navigation.
- [x] Customer dashboard manually verified.
- [x] Customer frontend production build verified.

**Deferred / Future Customer Portal Work**
- [ ] Dedicated automated customer portal API tests.
- [ ] Download invoice PDF.
- [ ] Customer notification preferences.
- [ ] Customer portal automated frontend testing.
- [ ] Online payment integration.
- [ ] Customer self-payment workflow.

**Important Architecture Decision:** Keep the existing Admin, Billing Staff, and Support Staff application as the internal staff portal. Customer access is separated through customer-level authorization and must never expose another customer's invoices, payments, or disputes.

Customer self-payment is intentionally deferred while the multi-agent workflow is developed. Existing staff payment recording remains available.

---

## 6. Development Phases

### Phase 1: Frontend Foundation and Dashboard

- [x] Install Lucide React.
- [x] Install Recharts.
- [x] Install React Router.
- [x] Configure initial styles and design system.
- [x] Create dashboard UI foundation.
- [x] Build customer management page.
- [x] Build invoice management page.
- [x] Build payment management page.
- [x] Build dispute management page.
- [x] Build refund management page.
- [x] Implement main-page URL navigation.
- [ ] Complete remaining dashboard analytics and responsive UI enhancements.

### Phase 1.5: Backend Testing and Validation

- [x] Configure isolated test database.
- [x] Configure pytest and coverage.
- [x] Test application setup, authentication, users, and RBAC.
- [x] Test customer management.
- [x] Test invoice management.
- [x] Test payment management.
- [x] Test dispute management.
- [x] Test refund management.
- [x] Execute full backend suite.
- [x] Confirm 210 passing tests after Refund Management.
- [x] Confirm 258 passing tests after RAG reranking.
- [ ] Refresh and document current overall backend coverage.
- [ ] Add dedicated customer portal automated tests.

### Phase 2: Core Billing Module

**Invoice Management**
- [x] Invoice models, schemas, services, and endpoints.
- [x] Invoice item management.
- [x] Billing calculations.
- [x] Invoice status management.
- [x] Issue Invoice workflow.
- [x] Invoice frontend integration.

**Payment Management**
- [x] Payment models, schemas, services, and endpoints.
- [x] Payment-to-invoice relationship.
- [x] Payment recording and allocation.
- [x] Partial and full payment handling.
- [x] Invoice status updates based on payments.
- [x] Payment validation and transaction safety.
- [x] Payment frontend interface and verification.

**Dispute Management**
- [x] Dispute models, schemas, services, and endpoints.
- [x] Invoice and payment dispute relationships.
- [x] Dispute status workflow.
- [x] Dispute comments and history.
- [x] Dispute RBAC.
- [x] Dispute API testing.
- [x] Dispute frontend interface and verification.

### Phase 3: Notification Management

<badge color="success">Implementation completed and merged into dev</badge>

- [x] Notification model, schemas, and service layer.
- [x] Email service implementation.
- [x] Notification delivery status tracking.
- [x] Notification retry handling.
- [x] Invoice, payment, and dispute event integrations.
- [x] Notification API endpoints and RBAC.
- [x] Header notification dropdown.
- [x] Retry Email functionality.
- [x] Role-based notification actions.
- [x] Open Email functionality.
- [x] Frontend build and manual verification.

**Pending Configuration — On Hold**
- [ ] Configure SMTP provider credentials.
- [ ] Verify actual email delivery.
- [ ] Verify delivery and retry behavior with a configured provider.

### Phase 4: Refund Management

<badge color="success">Backend and frontend implementation completed</badge>

**Refund Processing Approach:** Manual refund processing. The application tracks refund records and statuses; actual money transfers are performed externally by authorized staff.

**Refund Status Lifecycle**

`Pending → Successful`

`Pending → Failed`

- [x] Refund model and database migration.
- [x] Refund-to-payment relationship.
- [x] Full and partial refund support.
- [x] Multiple partial refunds.
- [x] Refund balance validation.
- [x] Pending and Successful refunds reserve refundable balance.
- [x] Failed refunds release reserved balance.
- [x] Row locking and transaction safety.
- [x] Refund APIs and RBAC.
- [x] Invoice net-paid calculations account for successful refunds.
- [x] Refund backend tests (36 passed).
- [x] Refund frontend implementation and manual verification.

**Pending**
- [ ] Refund created notification.
- [ ] Refund successful notification.
- [ ] Refund failed notification.

### Phase 5: Customer Portal

<badge color="success">Core backend and frontend implemented; additional work deferred</badge>

- [x] Separate customer authentication and session management.
- [x] Customer registration and verification APIs.
- [x] Customer login, refresh, and logout APIs.
- [x] Customer dashboard API.
- [x] Customer invoice, payment, refund, dispute, and notification read APIs.
- [x] Customer-level ownership filtering.
- [x] Customer login and registration frontend.
- [x] Customer dashboard frontend.
- [x] Customer login and dashboard manual verification.
- [ ] Dedicated automated customer portal API tests.
- [ ] Invoice PDF download.
- [ ] Customer notification preferences.
- [ ] Customer portal automated frontend testing.
- [ ] Online customer payment integration.

SMTP configuration and actual email verification remain on hold.

### Phase 6: RAG Implementation

<badge color="success">Core pipeline and reranking implementation merged into dev</badge>

- [x] Billing policy document ingestion pipeline.
- [x] PDF and DOCX text extraction.
- [x] Text cleaning and chunking.
- [x] Gemini embeddings integration.
- [x] PostgreSQL pgvector integration.
- [x] Vector similarity retrieval.
- [x] Full-text and hybrid retrieval.
- [x] Metadata-aware retrieval.
- [x] Reciprocal Rank Fusion (RRF).
- [x] Gemini 2.5 Flash chunk reranking.
- [x] RAG tests.
- [ ] Verify policy citation behavior for agent responses.
- [ ] Evaluate retrieval quality using representative policy questions.
- [ ] Integrate retrieval into the Policy Research Agent.

### Phase 7: Multi-Agent Development

<badge color="info">Current primary development priority</badge>

**Latest milestone:** The shared LangGraph state, Gemini-powered intent classifier, input guardrails, output guardrails, and initial Supervisor workflow have been implemented and merged into `dev`. The full backend suite was run after this work and all **322 tests passed**. LangGraph version verified in the development environment: `1.2.24`.

**Branching plan:** Keep specialized-agent development separate. Create `feature/payment-verification-agent` from the latest `dev` after verifying the local branch and working tree. The branch has not yet been confirmed as created.

**Objective:** Implement a production-oriented multi-agent workflow using LangGraph and integrate it with the existing billing modules and RAG pipeline.

**Planned Agents**

- [x] Initial Supervisor / Orchestrator Agent workflow (input validation, deterministic planning, conditional routing, and output validation).
- [ ] Payment Verification Agent.
- [ ] Policy Research Agent.
- [ ] Billing Analyst Agent.
- [ ] Dispute Resolution Agent.
- [ ] Refund Agent.
- [ ] Notification Agent.

**Shared State and Orchestration**
- [x] Design shared LangGraph agent state (`AgentState`, `AgentError`, `AgentResult`, and `Evidence`).
- [x] Define typed state fields and structured agent outputs.
- [x] Implement initial Supervisor input validation and intent-based planning.
- [x] Implement conditional workflow edges for accepted and blocked requests.
- [x] Add output guardrail validation for final response, workflow status, and evidence structure.
- [ ] Connect specialized agents to the Supervisor graph.
- [ ] Complete agent input/output contracts and workflow completion/escalation paths.
- [ ] Add recursion and execution limits.

**Agent Tools and Business Integration**
- [ ] Integrate existing invoice and payment read services.
- [ ] Integrate payment verification tools.
- [ ] Integrate policy retrieval and reranking.
- [ ] Integrate dispute investigation tools.
- [ ] Integrate refund assessment tools.
- [ ] Integrate notification tools.
- [ ] Reuse existing business services instead of duplicating financial logic.

**Safety and Reliability**
- [ ] Authenticate and authorize users before agent execution.
- [ ] Enforce backend authorization for every protected tool.
- [ ] Add input validation and guardrails.
- [ ] Add retry and timeout handling.
- [ ] Handle unavailable tools and services safely.
- [ ] Add idempotency for operations that may be retried.
- [ ] Prevent agents from independently executing unauthorized financial actions.
- [ ] Add human approval for sensitive financial operations.
- [ ] Preserve audit history and execution context.

### Phase 8: Financial Approval and Transaction Workflows

- [ ] Resolution recommendations.
- [ ] Human-in-the-loop approval workflow.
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
- [ ] Run the complete backend test suite on the current integration branch.
- [ ] Dedicated customer portal API tests.
- [ ] Agent workflow testing.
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

## 7. Development Architecture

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
| Dispute Resolution Agent | Investigate disputes and recommend evidence-based resolutions |
| Refund Agent | Assess refund eligibility and prepare recommendations for approval |
| Notification Agent | Prepare and trigger authorized notification workflows |

**Notification Architecture**

Business Event → Notification Service → Email Service → Customer

**Refund Architecture**

Successful Payment → Refund Record → Pending Status → Manual Processing → Successful / Failed

**Data Layer**

PostgreSQL + SQLAlchemy + Alembic + pgvector

**Agent Orchestration**

LangGraph shared state, nodes, conditional edges, retries, and human-in-the-loop checkpoints.

**Observability**

Langfuse for agent tracing, LLM monitoring, cost tracking, and evaluation.

**Testing Architecture**

Pytest + FastAPI TestClient + HTTPX + Isolated PostgreSQL Test Database + Pytest-Cov

**Internal Frontend Architecture**

React + TypeScript + Tailwind CSS + Axios + Role-Based UI Permissions

**Customer Frontend Architecture**

Separate Customer Portal + Customer-Level Authorization + Shared Backend APIs

---

## 8. Current Development Priorities

1. Inspect the current Git branch, working-tree changes, and integration status before making code changes.
2. Create `feature/payment-verification-agent` from the latest `dev` after confirming the local repository state.
3. Inspect the existing payment service and related models/schemas before implementing agent tools.
4. Implement the Payment Verification Agent using existing payment services and read-only operations.
5. Connect and test the Payment Verification Agent with the existing Supervisor workflow.
6. Integrate the Policy Research Agent with the existing hybrid retrieval and reranking pipeline.
7. Implement the Billing Analyst and Dispute Resolution Agents.
8. Implement the Refund Agent with strict authorization and human approval safeguards.
9. Integrate the Notification Agent with the existing notification service.
10. Add guardrails, retries, timeouts, idempotency, and safe failure handling.
11. Add agent workflow and tool authorization tests.
12. Integrate Langfuse and establish RAG/agent evaluation.
13. Keep SMTP configuration and real email delivery verification on hold until explicitly resumed.
14. Add dedicated automated customer portal API tests.
15. Complete remaining customer portal enhancements when the multi-agent workflow is stable.
16. Implement refund notification events.
17. Complete remaining frontend authentication and navigation verification.
18. Implement credit management and subscription/usage tracking.
19. Complete end-to-end testing and deployment.

---

## 9. Current Project Status Summary

| Module | Backend | Frontend | Testing |
|---|---|---|---|
| Infrastructure | Completed | Completed | Completed |
| Authentication and RBAC | Completed | Completed | Existing tests passed |
| Customer Management | Completed | Completed | Existing tests passed |
| Invoice Management | Completed | Completed | Existing tests passed |
| Payment Management | Completed | Completed | Existing tests passed |
| Dispute Management | Completed | Completed | Existing tests passed |
| Notification Management | Completed | Completed | Included in confirmed test suite |
| Refund Management | Completed | Completed | 36 refund tests passed; manual workflow verified |
| Customer Portal | Core APIs implemented | Login and dashboard implemented | Manual verification; dedicated automated tests deferred |
| RAG | Pipeline, hybrid retrieval, and reranking implemented | — | RAG tests passed in previously confirmed suite |
| Multi-Agent System | Initial Supervisor and guardrails implemented; specialized agents pending | — | 322 full-suite tests passed after initial implementation |
| Financial Approval Workflow | Planned | — | Planned |
| Observability | Planned | — | Planned |
| Credit Management | Planned | Planned | Planned |
| Subscription Management | Planned | Planned | Planned |
| Deployment | Planned | Planned | Planned |

---

## 10. Important Development Decisions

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

**5. Use Human Approval for Sensitive Financial Actions**

Agents can investigate and recommend financial actions. Actual sensitive operations must pass backend validation and the required approval workflow.

**6. Preserve Transaction Safety**

Continue using database transactions, row locking where required, idempotency, and immutable financial records to prevent duplicate or inconsistent financial operations.

---

**Project Goal:** Build a production-oriented autonomous AI billing and dispute resolution platform demonstrating full-stack development, secure API design, transactional financial workflows, event-driven notifications, RAG, multi-agent orchestration, tool calling, human-in-the-loop approvals, automated testing, observability, and financial transaction safeguards.