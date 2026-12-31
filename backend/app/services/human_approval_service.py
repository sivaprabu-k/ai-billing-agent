from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.human_approval import HumanApproval


APPROVAL_DECISIONS = {
    "approve": "Approved",
    "reject": "Rejected",
    "request_changes": "Requires Changes",
}


def create_approval_request(
    db: Session,
    thread_id: str,
    dispute_id: int,
    recommendation: dict,
    supporting_evidence: list,
    approval_reason: str,
) -> HumanApproval:
    """
    Create an approval request for a LangGraph workflow.

    Reuse an existing approval for the same thread to
    prevent duplicate records during workflow resumption.
    """

    existing_approval = db.scalar(
        select(HumanApproval).where(
            HumanApproval.thread_id == thread_id
        )
    )

    if existing_approval is not None:
        return existing_approval

    approval = HumanApproval(
        thread_id=thread_id,
        dispute_id=dispute_id,
        recommendation=recommendation,
        supporting_evidence=supporting_evidence,
        approval_reason=approval_reason,
        status="Pending",
    )

    try:
        db.add(approval)
        db.commit()
        db.refresh(approval)

    except Exception:
        db.rollback()
        raise

    return approval


def get_approval_by_id(
    db: Session,
    approval_id: int,
) -> HumanApproval | None:
    """Retrieve an approval request by ID."""

    return db.scalar(
        select(HumanApproval).where(
            HumanApproval.id == approval_id
        )
    )


def get_pending_approvals(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[HumanApproval]:
    """Retrieve pending approval requests."""

    return list(
        db.scalars(
            select(HumanApproval)
            .where(HumanApproval.status == "Pending")
            .order_by(HumanApproval.created_at.desc())
            .offset(skip)
            .limit(limit)
        ).all()
    )


def process_approval_decision(
    db: Session,
    approval_id: int,
    reviewer_id: int,
    reviewer_role: str,
    decision: str,
    reviewer_comment: str | None = None,
) -> HumanApproval | None:
    """Process a human decision for a pending approval."""

    approval = db.scalar(
        select(HumanApproval)
        .where(HumanApproval.id == approval_id)
        .with_for_update()
    )

    if approval is None:
        return None

    if approval.status != "Pending":
        raise ValueError(
            "This approval request has already been processed."
        )

    if decision not in APPROVAL_DECISIONS:
        raise ValueError(
            "Invalid approval decision."
        )

    approval.status = APPROVAL_DECISIONS[decision]
    approval.decision = decision
    approval.reviewer_id = reviewer_id
    approval.reviewer_role = reviewer_role
    approval.reviewer_comment = reviewer_comment
    approval.decided_at = datetime.now(timezone.utc)

    try:
        db.commit()
        db.refresh(approval)

    except Exception:
        db.rollback()
        raise

    return approval

