from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class RefundCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    payment_id: int = Field(gt=0)

    amount: Decimal = Field(
        gt=Decimal("0.00"),
        max_digits=12,
        decimal_places=2,
    )

    refund_reference: str | None = Field(
        default=None,
        max_length=100,
    )

    refund_reason: str = Field(
        min_length=1,
    )

    refund_date: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
    )

    notes: str | None = None


class RefundStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["Successful", "Failed"]


class RefundResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    payment_id: int
    amount: Decimal
    refund_reference: str | None
    refund_reason: str
    refund_date: datetime
    status: str
    notes: str | None


class RefundPagination(BaseModel):
    page: int
    limit: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool


class RefundListResponse(BaseModel):
    items: list[RefundResponse]
    pagination: RefundPagination
