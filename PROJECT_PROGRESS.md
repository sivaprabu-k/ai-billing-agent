# PROJECT PROGRESS
## Autonomous AI Billing & Dispute Resolution System

**Project Status:** In Development

**Current AI Development Branch:** `feature/rag-pipeline` (tracking `origin/feature/rag-pipeline`). SMTP configuration is deferred.

---

## 1. Project Overview

Building an autonomous AI-powered billing and dispute resolution platform using FastAPI, React, LangGraph, LangChain, Gemini, PostgreSQL, pgvector, and Langfuse.

The system investigates billing issues, retrieves relevant policies, analyzes invoice discrepancies, recommends resolutions, and manages financial approval workflows.

The initial release is designed as a single-company application with internal user roles. A separate customer portal and multi-tenant SaaS support are planned as future enhancements.

---

## 2. Technology Stack

| Layer | Technology | Status |
|---|---|---|
| Frontend | React + TypeScript | Implemented |
| Build Tool | Vite | Configured |
| Styling | Tailwind CSS v4 | Configured |
| Icons | Lucide React | Installed |
| Charts | Recharts | Installed |
| Routing | React Router | Installed; current navigation uses History API |
| HTTP Client | Axios | Integrated |
| Backend | FastAPI | Configured |
| Database | PostgreSQL 17 | Connected |
| ORM | SQLAlchemy | Configured |
| Migrations | Alembic | Initialized |
| Authentication | JWT | Implemented |
| Authorization | Role-Based Access Control | Implemented |
| Password Security | Argon2 | Implemented |
| Testing | Pytest | Configured |
| Coverage | Pytest-Cov | Configured |
| HTTP Testing | HTTPX | Installed |
| AI Model | Gemini 2.5 Flash | Planned |
| AI Framework | LangChain | Planned |
| Orchestration | LangGraph | Planned |
| Vector Search | pgvector | Available; integration planned |
| Observability | Langfuse | Planned |
| Email Notifications | SMTP / Email Provider | Email service implemented; provider credentials and delivery verification pending |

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
- [x] User model.
- [x] User session model.
- [x] Pydantic user schemas.
- [x] Authentication schemas.
- [x] Password hashing with Argon2.
- [x] JWT access token generation.
- [x] JWT refresh token generation.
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
- [x] Customer schemas.
- [x] Customer service layer.
- [x] Customer creation API.
- [x] Customer listing API with pagination.
- [x] Customer search and status filtering.
- [x] Customer retrieval API.
- [x] Customer update API.
- [x] Customer deactivation API (soft deletion).
- [x] Customer endpoint RBAC integration.
- [x] Customer API testing for all three roles.

**Invoice Management**
- [x] Invoice model and database migration.
- [x] Invoice item model and database relationship.
- [x] Invoice schemas.
- [x] Invoice service layer.
- [x] Invoice creation API.
- [x] Invoice listing API with pagination.
- [x] Invoice search and status filtering.
- [x] Invoice retrieval API.
- [x] Invoice update API.
- [x] Invoice item creation.
- [x] Invoice item update.
- [x] Invoice item deletion.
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
- [x] Payment schemas.
- [x] Payment service layer.
- [x] Payment recording API.
- [x] Payment listing API with pagination.
- [x] Payment search and status filtering.
- [x] Payment retrieval API.
- [x] Invoice payment history API.
- [x] Invoice payment summary API.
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
- [x] Dispute model and database migration.
- [x] Dispute history model and database relationship.
- [x] Dispute schemas.
- [x] Dispute service layer.
- [x] Dispute creation API.
- [x] Dispute listing API with pagination.
- [x] Dispute search and status filtering.
- [x] Dispute retrieval API.
- [x] Invoice-related dispute support.
- [x] Payment-related dispute support.
- [x] Validation when both invoice and payment are provided.
- [x] Customer information derived from invoice/payment relationships.
- [x] Dispute status workflow: Open → Under Review → Resolved / Rejected.
- [x] Dispute status update API.
- [x] Dispute resolution API.
- [x] Dispute rejection API.
- [x] Dispute comment functionality.
- [x] Dispute history and audit timeline.
- [x] User and role information in dispute history.
- [x] Database row locking for dispute operations.
- [x] Role-based dispute permissions.
- [x] Support Staff read/create/comment permissions.
- [x] Admin and Billing Staff status update, resolution, and rejection permissions.
- [x] Dispute API testing.
- [x] Dispute frontend integration and manual verification.
- [x] Dispute Management feature merged into `dev`.

**Notification Management**
- [x] Notification model and database migration.
- [x] Notification schemas.
- [x] Notification service layer.
- [x] Email service using Python SMTP libraries.
- [x] SMTP configuration settings added.
- [x] Notification creation and persistence.
- [x] Notification delivery status tracking.
- [x] Pending, Sent, and Failed notification statuses.
- [x] Notification retry handling.
- [x] Maximum retry limit.
- [x] Notification listing API with pagination.
- [x] Notification retrieval API.
- [x] Notification creation API.
- [x] Notification retry API.
- [x] Notification search and status filtering.
- [x] Invoice Issued notification integration.
- [x] Payment Successful notification integration.
- [x] Dispute creation notification integration.
- [x] Dispute status update notification integration.
- [x] Dispute resolution and rejection notification integration.
- [x] Notification errors do not roll back the primary business transaction.
- [x] Admin and Billing Staff notification creation and retry permissions.
- [x] Support Staff read-only notification access.
- [x] Notification backend merged into `dev`.

**Notification Frontend**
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
- [x] Notification frontend build verification.
- [x] Manual notification dropdown verification.
- [x] Notification retry workflow verification.
- [x] Notification frontend merged into `dev`.

**Pending Notification Configuration — On Hold**
- [ ] Configure actual SMTP provider credentials.
- [ ] Verify real email delivery.
- [ ] Verify Open Email with a Sent notification.
- [ ] Verify delivery using the configured email provider.

**SMTP Work Plan — Deferred**
- [ ] Configure Gmail SMTP credentials through environment variables.
- [ ] Verify customer email verification delivery end to end.
- [ ] Verify notification delivery and retry behavior with the configured provider.

**Current Decision:** SMTP configuration is intentionally on hold. No provider credentials have been configured, and no real email delivery testing has been performed. Resume this work only when explicitly requested.

**Security:** Keep SMTP credentials in environment variables; never commit secrets to Git.

**Important:** SMTP credentials must remain in environment variables and must never be committed to Git. A notification marked Sent indicates that the SMTP server accepted the message, not guaranteed inbox delivery.

### Backend Testing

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

**Test Modules**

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
| **Previously confirmed total before Refund Management** | **158** | **158 Passed** |
| **Latest confirmed full-suite total after Refund Management** | **210** | **210 Passed** |

**Important Test Scenarios**
- [x] Authentication and token lifecycle.
- [x] User management and role assignment.
- [x] Customer CRUD operations and permissions.
- [x] Customer search, filtering, and pagination.
- [x] Invoice CRUD operations.
- [x] Invoice item management.
- [x] Invoice financial calculations.
- [x] Invoice status validation.
- [x] Invoice issuance permissions.
- [x] Issued invoice modification protection.
- [x] Issued invoice deletion protection.
- [x] Payment recording and validation.
- [x] Partial and full payment scenarios.
- [x] Overpayment prevention.
- [x] Duplicate payment reference validation.
- [x] Payment role-based access.
- [x] Dispute creation and validation.
- [x] Invoice and payment dispute relationships.
- [x] Dispute status transitions.
- [x] Dispute resolution and rejection.
- [x] Dispute comments and history.
- [x] Dispute role-based access.
- [x] Unauthorized access validation.

**Full Test Suite Command:**

```bash
python -m pytest --cov=app --cov-report=term-missing
```

**Latest Confirmed Result:** 210 tests passed, including 36 Refund Management tests.

Note: Coverage should be updated after generating a fresh coverage report. Refund Management is now implemented and its backend tests are included in the latest confirmed full-suite result.

### Frontend

**Project Setup**
- [x] React + TypeScript project initialized.
- [x] Vite configuration.
- [x] Tailwind CSS v4 integration.
- [x] Frontend folder structure.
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

**Authentication UI**
- [x] Login page.
- [x] Login API integration.
- [x] Logout functionality.
- [x] Authenticated user state management.
- [x] Role information available to frontend components.
- [x] Authentication session storage.
- [x] Automatic access-token refresh integration.
- [ ] Verify automatic refresh using an actually expired access token.
- [ ] Verify concurrent 401 response handling.
- [ ] Verify invalid or expired refresh-token handling.

**Main Application Navigation**
- [x] State-based main-page navigation.
- [x] URL-based main-page navigation using browser History API.
- [x] Direct navigation to supported main-page URLs.
- [x] Browser Back and Forward navigation using popstate.
- [x] Main-page path mapping.
- [ ] Complete nested URL navigation for create and detail views.
- [ ] Synchronize pagination, search, and filters with query parameters.
- [ ] Verify refresh behavior on nested URLs.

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
- [x] Invoice creation interface.
- [x] Invoice editing interface.
- [x] Invoice details view.
- [x] Invoice API integration.
- [x] Invoice item management.
- [x] Invoice deletion.
- [x] Role-based invoice actions.
- [x] Issue Invoice action.
- [x] Issue confirmation dialog.
- [x] Invoice status update after issuance.
- [x] Hide editing and deletion actions for issued invoices.
- [x] Customer selection through searchable customer API integration.
- [x] Frontend production build verification.

**Payment Management UI**
- [x] Payment management page.
- [x] Payment statistics cards.
- [x] Payment search and status filtering.
- [x] Payment table.
- [x] Server-side pagination.
- [x] Record Payment modal.
- [x] Invoice selection and outstanding balance display.
- [x] Payment amount validation.
- [x] Payment Details modal.
- [x] Payment API integration.
- [x] Payment list refresh after recording.
- [x] Role-based payment actions.
- [x] Support Staff read-only access.
- [x] Payments sidebar navigation.
- [x] Payments integration into App.tsx.
- [x] Manual payment recording verification.
- [x] Partial payment workflow verification.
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
- [x] Resolve Dispute workflow.
- [x] Reject Dispute workflow.
- [x] Add comment functionality.
- [x] Dispute history and audit timeline.
- [x] Customer information display.
- [x] User information display in dispute history.
- [x] Role-based dispute actions.
- [x] Support Staff read/create/comment permissions.
- [x] Disputes sidebar navigation.
- [x] Disputes integration into App.tsx.
- [x] Manual frontend workflow verification.
- [x] Frontend production build verification.

**Notification Management UI**
- [x] Notification API service.
- [x] Notification TypeScript types.
- [x] Header notification bell.
- [x] Notification dropdown with recent notifications.
- [x] Notification status display.
- [x] Failed notification error details.
- [x] Retry Email action for Admin and Billing Staff.
- [x] Support Staff read-only notification access.
- [x] Open Email action for Sent notifications.
- [x] Prefilled email draft using recipient, subject, and message.
- [x] Loading, empty, and error states.
- [x] Manual frontend verification.
- [x] Frontend production build verification.
- [x] Notification frontend merged into `dev`.

---

## 4. Development Phases

### Phase 1: Frontend Foundation and Dashboard

**Branch:** `feature/frontend-dashboard-ui`

**Design Reference:** Dark SaaS billing dashboard with black backgrounds, neon-purple accents, financial analytics, sidebar navigation, and modern cards.

Tasks:

- [x] Install Lucide React.
- [x] Install Recharts.
- [x] Install React Router.
- [x] Configure initial styles and design system.
- [x] Create dashboard UI foundation.
- [x] Build customer management page.
- [x] Implement customer search and status filtering.
- [x] Build invoice management page.
- [x] Build payment management page.
- [x] Build dispute management page.
- [x] Implement main-page URL navigation.
- [ ] Complete remaining sidebar navigation.
- [ ] Complete dashboard header.
- [ ] Build dashboard KPI cards.
- [ ] Build revenue analytics chart.
- [ ] Build recent activity section.
- [ ] Build recent payments table.
- [ ] Complete responsive UI.

### Phase 1.5: Backend Testing and Validation

- [x] Configure isolated test database.
- [x] Configure pytest and coverage.
- [x] Test application setup.
- [x] Test authentication workflows.
- [x] Test user management.
- [x] Test RBAC permissions.
- [x] Test customer management.
- [x] Test invoice management.
- [x] Test invoice issuance.
- [x] Test payment management.
- [x] Test dispute management.
- [x] Execute complete backend test suite.
- [x] Achieve 153 passing tests.
- [x] Notification-related backend work completed.
- [x] Latest confirmed full-suite result: 210 passing tests, including 36 refund tests.
- [ ] Refresh and document overall backend coverage.
- [ ] Commit and merge any remaining testing changes.

### Phase 2: Core Billing Module

**Invoice Management**
- [x] Invoice model, schemas, services, and endpoints.
- [x] Invoice item management.
- [x] Billing calculations.
- [x] Invoice status management.
- [x] Issue Invoice workflow.
- [x] Invoice frontend integration.

**Payment Management**
- [x] Payment model, schemas, services, and endpoints.
- [x] Payment-to-invoice relationship.
- [x] Payment recording and allocation.
- [x] Partial payment handling.
- [x] Full payment handling.
- [x] Invoice status updates based on payments.
- [x] Payment validation and transaction safety.
- [x] Payment frontend interface.
- [x] Payment API testing.
- [x] Payment frontend build and manual verification.

**Dispute Management**
- [x] Dispute model, schemas, services, and endpoints.
- [x] Invoice and payment dispute relationships.
- [x] Dispute status workflow.
- [x] Dispute comments and history.
- [x] Dispute RBAC.
- [x] Dispute API testing.
- [x] Dispute frontend interface.
- [x] Dispute frontend manual verification.

### Phase 3: Notification Management

<badge color="success">Completed and merged into dev</badge>

**Backend**
- [x] Notification model and database migration.
- [x] Notification schemas.
- [x] Notification service layer.
- [x] Email service implementation.
- [x] Notification delivery status tracking.
- [x] Notification retry handling.
- [x] Invoice, payment, and dispute event integrations.
- [x] Notification API endpoints.
- [x] Notification RBAC.

**Frontend**
- [x] Header notification dropdown.
- [x] Recent notification display.
- [x] Retry Email functionality.
- [x] Role-based notification actions.
- [x] Open Email functionality.
- [x] Loading, error, and empty states.
- [x] Frontend build and manual verification.

**Pending Configuration — On Hold**
- [ ] Configure SMTP provider credentials.
- [ ] Verify actual email delivery.
- [ ] Verify email delivery and retry behavior with a configured SMTP provider.

**Design Principle:** Notifications are triggered by business events and handled through the Notification Service. Notification failures should not roll back the primary business transaction.

### Phase 4: Refund Management

<badge color="success">Backend and frontend implementation completed and manually verified</badge>

**Refund Processing Approach: Manual Refund Processing**

The application will track refund records and their processing status. Actual money transfers will be performed externally by authorized staff.

**Refund Status Lifecycle**

`Pending → Successful`

`Pending → Failed`

Successful and Failed are terminal statuses for the initial version.

**Refund Database Design**
- [x] Refund model and database migration.
- [x] Refund-to-payment relationship (one payment can have multiple refunds).
- [x] Refund reference, reason, notes, amount, date, and status fields.

**Refund Business Logic**
- [x] Only successful payments can be refunded.
- [x] Full and partial refund support.
- [x] Multiple partial refunds against one payment.
- [x] Refund amount must be greater than zero.
- [x] Prevent total Pending and Successful refunds from exceeding the original payment amount.
- [x] Failed refunds release the reserved refundable amount.
- [x] Successful refunds count toward the completed refunded amount.
- [x] Database row locking and transaction safety.
- [x] Preserve original payment records; no payment update/delete endpoints.
- [x] No physical deletion of refund records.
- [x] Update invoice payment summary calculations to account for successful refunds.
- [x] Recalculate invoice net paid and outstanding amounts after successful refunds.

**Refund Backend**
- [x] Refund schemas and service layer.
- [x] Refund creation API.
- [x] Refund listing API with pagination, search, and status filtering.
- [x] Refund retrieval API.
- [x] Payment refund history API.
- [x] Refund status update API.
- [x] Refund RBAC: Admin/Billing Staff create and update status; all roles can read.
- [x] Pending, Successful, and Failed status handling.
- [x] Refund backend tests (36 passed).
- [x] Full backend test suite (210 passed).

**Refund Frontend**
- [x] Refund management page and statistics cards.
- [x] Refund search and status filtering.
- [x] Refund table and server-side pagination.
- [x] Create Refund modal with payment verification and available-balance validation.
- [x] Refund details modal.
- [x] Pending refund status update interface (Successful / Failed).
- [x] Role-based refund actions; Support Staff have read-only access.
- [x] Refund TypeScript interfaces and API service integration.
- [x] Refunds sidebar navigation and App.tsx route integration (`/refunds`).
- [x] Browser History API navigation support.
- [x] Frontend production build verification.
- [x] Manual frontend verification, including successful status update and invoice recalculation.

**Notification Integration**
- [ ] Refund created notification.
- [ ] Refund successful notification.
- [ ] Refund failed notification.

**Initial API Design**

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/refunds/` | Create refund |
| GET | `/refunds/` | List refunds |
| GET | `/refunds/{refund_id}` | Retrieve refund |
| GET | `/refunds/payment/{payment_id}` | Retrieve refunds for a payment |
| PATCH | `/refunds/{refund_id}/status` | Update refund status |

**Initial RBAC Design**
- Admin and Billing Staff: Create refunds and update refund status.
- Admin, Billing Staff, and Support Staff: View refund records.
- No physical refund deletion.

**Important Financial Rule:** Pending refunds reserve part of the refundable amount. Successful refunds count as completed refunds. Failed refunds release the reserved amount. All refund amount checks must be transaction-safe to prevent concurrent over-refunds.

### Phase 5: Customer Portal

<badge color="success">Backend APIs implemented and manually verified; automated tests deferred</badge>

**Separate Customer-Facing Application**

**Customer Authentication and Profile**
- [x] Customer registration API.
- [x] Email verification token generation and verification endpoint.
- [x] Customer login, access-token refresh, and logout APIs.
- [x] Separate customer session and authentication validation.
- [x] Customer profile (`/customers/me`) API.
- [x] Staff/customer authentication separation.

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
- [ ] Dedicated automated customer portal API tests (deferred until after SMTP configuration).

**Remaining Customer Portal Work**
- [ ] Configure SMTP provider credentials and verify customer email verification delivery (deferred; currently on hold).
- [ ] Build the customer portal frontend.
- [ ] Download invoice PDF.
- [ ] Online payment integration (future enhancement).
- [ ] Customer notification preferences.
- [ ] Customer portal frontend testing.

**Branch:** `feature/customer-portal-apis` (customer portal backend implementation).

**Important Architecture Decision:** Keep the existing Admin, Billing Staff, and Support Staff application as the internal staff portal. Customer access is separated through customer-level authorization and must never expose another customer's invoices, payments, or disputes.

### Phase 6: Credit Management and Additional Billing Features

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

### Phase 7: RAG Implementation

**Current Branch:** `feature/rag-pipeline`

**Status:** Branch created and pushed to `origin/feature/rag-pipeline`; implementation work is the current development focus.

- [ ] Billing policy document management.
- [ ] Document ingestion.
- [ ] PDF and DOCX text extraction.
- [ ] Text cleaning and chunking.
- [ ] Gemini embeddings integration.
- [ ] PostgreSQL pgvector integration.
- [ ] Vector similarity search.
- [ ] Hybrid retrieval.
- [ ] Metadata filtering.
- [ ] Policy citations.
- [ ] Retrieval relevance evaluation.
- [ ] RAG evaluation.

### Phase 8: Multi-Agent Development

**Status:** Planned next phase, to build on the RAG pipeline and integrate the Policy Research Agent with policy retrieval.

- [ ] Payment Verification Agent.
- [ ] Policy Research Agent.
- [ ] Billing Analyst Agent.
- [ ] Dispute Resolution Agent.
- [ ] Refund Agent.
- [ ] Notification Agent.
- [ ] Supervisor Agent.
- [ ] LangGraph workflow orchestration.
- [ ] Agent tool calling.
- [ ] Shared agent state management.
- [ ] Conditional workflow routing.
- [ ] Agent retry and failure handling.
- [ ] Agent workflow validation.
- [ ] Backend authorization before financial agent tool execution.

### Phase 9: Financial Approval and Transaction Workflows

- [ ] Resolution recommendations.
- [ ] Credit approval workflow.
- [ ] Human-in-the-loop approval.
- [ ] Credit transaction management.
- [ ] Refund and credit execution safeguards.
- [ ] Audit logging.
- [ ] Financial validation.
- [ ] Idempotency and transaction safety.

### Phase 10: Observability and Evaluation

- [ ] Langfuse integration.
- [ ] Agent tracing.
- [ ] LLM request and response monitoring.
- [ ] Token usage and cost tracking.
- [ ] Agent performance evaluation.
- [ ] RAG retrieval evaluation.
- [ ] Error and failure monitoring.
- [ ] Workflow execution tracking.

### Phase 11: Testing and Deployment

- [x] Initial backend testing for application setup, authentication, users, and RBAC.
- [x] Internal staff customer API testing.
- [x] Invoice API testing.
- [x] Invoice issuance testing.
- [x] Payment API testing.
- [x] Dispute API testing.
- [x] Payment and dispute frontend manual verification.
- [x] Latest confirmed existing backend full-suite result: 210 passing tests.
- [x] Refund backend API and business-logic testing (36 refund tests passed).
- [x] Customer portal APIs manually verified, including cross-customer ownership checks.
- [ ] Dedicated automated customer portal API tests (planned after SMTP configuration).
- [ ] Additional backend unit and API testing for future modules.
- [ ] Invoice and payment integration testing.
- [ ] Notification delivery and retry testing with configured SMTP.
- [ ] Frontend automated testing.
- [ ] Agent workflow testing.
- [ ] RAG evaluation.
- [ ] End-to-end testing.
- [ ] Docker configuration.
- [ ] CI/CD pipeline.
- [ ] Backend deployment.
- [ ] Frontend deployment.
- [ ] Production environment configuration.

---

## 5. Development Architecture

**Backend Architecture**

Models → Schemas → Services → API Endpoints

**AI Architecture**

User Request → Authentication and Authorization → Supervisor Agent → Specialized Agents → Tools and RAG → Human Approval (when required) → Response

**Notification Architecture**

Business Event → Notification Service → Email Service → Customer

**Refund Architecture**

Successful Payment → Refund Record → Pending Status → Manual Processing → Successful / Failed

**Data Layer**

PostgreSQL + SQLAlchemy + Alembic + pgvector

**Observability**

Langfuse for agent tracing, LLM monitoring, and evaluation.

**Testing Architecture**

Pytest + FastAPI TestClient + HTTPX + Isolated PostgreSQL Test Database + Pytest-Cov

**Internal Frontend Architecture**

React + TypeScript + Tailwind CSS + Axios + Role-Based UI Permissions

**Future Customer Frontend Architecture**

Separate Customer Portal + Customer-Level Authorization + Shared Backend APIs

---

## 6. Current Development Priorities

1. Implement the RAG pipeline on `feature/rag-pipeline`, starting with policy document ingestion, extraction, chunking, embeddings, and pgvector storage.
2. Implement and evaluate semantic, hybrid, and metadata-filtered policy retrieval with citations.
3. Integrate the RAG pipeline into the Policy Research Agent.
4. Design and implement the LangGraph multi-agent workflow, shared state, routing, and specialized agents.
5. Add agent tool authorization, guardrails, retries, and failure handling.
6. Add RAG and agent evaluations, then integrate Langfuse observability.
7. Keep SMTP configuration and real email delivery verification on hold until explicitly resumed.
8. Write dedicated automated tests for the customer portal APIs.
9. Build the separate Customer Portal frontend.
10. Integrate refund-created, refund-successful, and refund-failed events with Notification Management.
11. Complete automatic access-token refresh verification and remaining frontend navigation work.
12. Implement Credit Transaction Management and subscription/usage tracking.
13. Complete end-to-end testing and deployment.

---

## 7. Current Project Status Summary

| Module | Backend | Frontend | Testing |
|---|---|---|---|
| Infrastructure | Completed | Completed | Completed |
| Authentication and RBAC | Completed | Completed | Completed |
| Customer Management | Completed | Completed | Completed |
| Invoice Management | Completed | Completed | Completed |
| Payment Management | Completed | Completed | Completed |
| Dispute Management | Completed | Completed | Completed |
| Notification Management | Completed | Completed | Included in 210-test full-suite result |
| Refund Management | Completed | Completed | 36 refund tests passed; manual workflow verified |
| Customer Portal | Backend APIs implemented; SMTP configuration deferred | Planned | Manual API verification completed; dedicated automated tests deferred |
| Credit Management | Planned | Planned | Planned |
| Subscription Management | Planned | Planned | Planned |
| RAG | Branch created; implementation starting | — | Planned |
| Multi-Agent System | Planned | Planned | Planned |
| Observability | Planned | — | Planned |
| Deployment | Planned | Planned | Planned |

---

**Project Goal:** Build a production-oriented autonomous AI billing and dispute resolution platform demonstrating full-stack development, secure API design, transactional financial workflows, event-driven notifications, RAG, multi-agent orchestration, tool calling, human-in-the-loop approvals, automated testing, and financial transaction safeguards.