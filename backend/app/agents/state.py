
from typing import Annotated, TypedDict
from operator import add


class AgentError(TypedDict):
    agent: str
    error_type: str
    message: str
    retryable: bool


class AgentResult(TypedDict):
    agent: str
    status: str
    summary: str
    data: dict


class Evidence(TypedDict):
    source: str
    source_id: int | str
    content: str
    relevance_score: float | None


class AgentState(TypedDict, total=False):
    # Request context
    request_id: str
    principal_type: str
    user_id: int
    user_role: str
    query: str

    # Identified billing entities
    customer_id: int | None
    invoice_id: int | None
    payment_id: int | None
    dispute_id: int | None

    # Supervisor workflow
    intent: str
    plan: list[str]
    current_agent: str

    # Agent outputs
    agent_results: Annotated[list[AgentResult], add]
    evidence: Annotated[list[Evidence], add]

    # Guardrail information
    guardrail_status: str
    guardrail_reason: str | None

    # Human-in-the-Loop approval information
    requires_approval: bool
    approval_id: int | None
    approval_status: str
    approval_required_reason: str | None
    approval_decision: str | None
    approval_comment: str | None
    approval_reviewer_id: int | None
    approval_reviewer_role: str | None

    # Workflow execution
    retry_count: int
    errors: Annotated[list[AgentError], add]

    # Final output
    final_response: str
    workflow_status: str
