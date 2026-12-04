from datetime import datetime
from typing import Literal
from pydantic import Field, field_validator
from pydantic import BaseModel, ConfigDict, EmailStr
from app.schemas.customer import CustomerSummaryResponse


class NotificationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    customer_id: int = Field(gt=0)
    invoice_id: int | None = Field(default=None, gt=0)
    payment_id: int | None = Field(default=None, gt=0)
    dispute_id: int | None = Field(default=None, gt=0)

    notification_type: str = Field(min_length=1, max_length=50)
    subject: str = Field(min_length=1, max_length=255)
    message: str = Field(min_length=1)

    @field_validator(
        "notification_type",
        "subject",
        "message",
    )
    @classmethod
    def validate_non_empty_strings(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Field cannot be empty")

        return value


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    invoice_id: int | None
    payment_id: int | None
    dispute_id: int | None
    notification_type: str
    channel: Literal["Email"]
    recipient: EmailStr
    subject: str
    message: str
    status: Literal["Pending", "Sent", "Failed"]
    retry_count: int
    last_attempt_at: datetime | None
    sent_at: datetime | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime
    customer: CustomerSummaryResponse | None = None


class NotificationPagination(BaseModel):
    page: int
    limit: int
    total_items: int
    total_pages: int
    has_next: bool
    has_previous: bool


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
    pagination: NotificationPagination
