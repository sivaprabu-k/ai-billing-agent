from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)
from app.schemas.customer import CustomerSummaryResponse
from app.schemas.user import UserSummaryResponse


class DisputeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    invoice_id: int | None = Field(
        default=None,
        gt=0,
    )

    payment_id: int | None = Field(
        default=None,
        gt=0,
    )

    dispute_type: str = Field(
        min_length=1,
        max_length=50,
    )

    description: str = Field(
        min_length=1,
    )

    disputed_amount: Decimal = Field(
        gt=Decimal("0.00"),
        max_digits=12,
        decimal_places=2,
    )

    @model_validator(mode="after")
    def validate_invoice_or_payment(self):
        if self.invoice_id is None and self.payment_id is None:
            raise ValueError(
                "Either invoice_id or payment_id must be provided"
            )

        return self


class DisputeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_id: int | None
    payment_id: int | None
    dispute_type: str
    description: str
    disputed_amount: Decimal
    status: str
    resolution: str | None
    resolved_by: int | None
    resolved_at: datetime | None
    created_at: datetime
    updated_at: datetime
    customer: CustomerSummaryResponse | None = None


class DisputeStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["Under Review"]
    comment: str | None = None


class DisputeCommentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    comment: str = Field(
        min_length=1,
    )


class DisputeResolution(BaseModel):
    model_config = ConfigDict(extra="forbid")

    resolution: str = Field(
        min_length=1,
    )


class DisputeRejection(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: str = Field(
        min_length=1,
    )


class DisputeHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dispute_id: int
    action: str
    previous_status: str | None
    new_status: str | None
    changed_by: int
    user: UserSummaryResponse | None = None
    comment: str | None
    created_at: datetime
    updated_at: datetime


class DisputePagination(BaseModel):
    page: int
    limit: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool


class DisputeListResponse(BaseModel):
    items: list[DisputeResponse]
    pagination: DisputePagination


class DisputeHistoryListResponse(BaseModel):
    items: list[DisputeHistoryResponse]
    pagination: DisputePagination
