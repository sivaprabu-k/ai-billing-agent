from datetime import datetime, timezone
from decimal import Decimal
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)


class PaymentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    invoice_id: int = Field(gt=0)

    amount: Decimal = Field(
        gt=Decimal("0.00"),
        max_digits=12,
        decimal_places=2,
    )

    payment_method: str = Field(
        min_length=1,
        max_length=30,
    )

    payment_reference: str | None = Field(
        default=None,
        max_length=100,
    )

    payment_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
    )

    notes: str | None = None


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_id: int
    amount: Decimal
    payment_method: str
    payment_reference: str | None
    payment_date: datetime
    status: str
    notes: str | None


class PaymentSummary(BaseModel):
    invoice_id: int
    total_paid: Decimal
    outstanding_balance: Decimal


class PaymentPagination(BaseModel):
    page: int
    limit: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool


class PaymentListResponse(BaseModel):
    items: list[PaymentResponse]
    pagination: PaymentPagination