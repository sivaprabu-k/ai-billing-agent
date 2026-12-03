from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base, TimestampMixin


class Dispute(Base, TimestampMixin):
    __tablename__ = "disputes"

    __table_args__ = (
        CheckConstraint(
            "invoice_id IS NOT NULL OR payment_id IS NOT NULL",
            name="ck_disputes_invoice_or_payment",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    invoice_id: Mapped[int | None] = mapped_column(
        ForeignKey("invoices.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    payment_id: Mapped[int | None] = mapped_column(
        ForeignKey("payments.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )

    dispute_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    disputed_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="Open",
        nullable=False,
        index=True,
    )

    resolution: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    resolved_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    invoice: Mapped["Invoice | None"] = relationship(
        "Invoice",
        back_populates="disputes",
    )

    payment: Mapped["Payment | None"] = relationship(
        "Payment",
        back_populates="disputes",
    )

    resolver: Mapped["User | None"] = relationship(
        "User",
        back_populates="resolved_disputes",
    )

    history: Mapped[list["DisputeHistory"]] = relationship(
        "DisputeHistory",
        back_populates="dispute",
    )

    @property
    def customer(self):
        """Return the customer associated with the dispute."""

        if self.invoice is not None:
            return self.invoice.customer

        if self.payment is not None and self.payment.invoice is not None:
            return self.payment.invoice.customer

        return None
