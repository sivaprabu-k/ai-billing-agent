from pydantic import BaseModel, ConfigDict, Field


class AgentQueryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        min_length=3,
        max_length=2000,
    )

    invoice_id: int | None = Field(
        default=None,
        gt=0,
    )

    payment_id: int | None = Field(
        default=None,
        gt=0,
    )

    dispute_id: int | None = Field(default=None, gt=0)
