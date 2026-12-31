from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


ApprovalDecision = Literal[
    "approve",
    "reject",
    "request_changes",
]


ApprovalStatus = Literal[
    "Pending",
    "Approved",
    "Rejected",
    "Requires Changes",
]


class HumanApprovalCreate(BaseModel):
    dispute_id: int = Field(gt=0)
    recommendation: dict
    supporting_evidence: list[dict]
    approval_reason: str = Field(min_length=1)


class HumanApprovalDecision(BaseModel):
    decision: ApprovalDecision
    reviewer_comment: str | None = None


class HumanApprovalResponse(BaseModel):
    id: int
    dispute_id: int
    recommendation: dict
    supporting_evidence: list[dict]
    approval_reason: str
    status: ApprovalStatus
    reviewer_id: int | None
    reviewer_role: str | None
    decision: str | None
    reviewer_comment: str | None
    decided_at: datetime | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
