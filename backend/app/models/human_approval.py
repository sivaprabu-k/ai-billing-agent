from datetime import datetime
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base, TimestampMixin


class HumanApproval(Base, TimestampMixin):
    __tablename__ = "human_approvals"

    __table_args__ = (
        CheckConstraint(
            "status IN ('Pending', 'Approved', 'Rejected', 'Requires Changes')",
            name="ck_human_approvals_status",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    dispute_id: Mapped[int] = mapped_column(
        ForeignKey("disputes.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    thread_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    # Original AI recommendation and supporting evidence
    recommendation: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
    )

    supporting_evidence: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
    )

    approval_reason: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    # Approval workflow
    status: Mapped[str] = mapped_column(
        String(30),
        default="Pending",
        nullable=False,
        index=True,
    )

    # Human reviewer information
    reviewer_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    reviewer_role: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    decision: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    reviewer_comment: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    decided_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
