"""Vacation-related tool argument schemas."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class CreateVacationRequestArgs(BaseModel):
    employee_id: int = Field(description="Numeric employee ID", gt=0)
    start_date: date = Field(description="First vacation date in YYYY-MM-DD format")
    end_date: date = Field(description="Last vacation date in YYYY-MM-DD format")
    reason: str | None = Field(default=None, description="Optional reason for the vacation")

    @model_validator(mode="after")
    def validate_dates(self) -> "CreateVacationRequestArgs":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class ListVacationRequestsArgs(BaseModel):
    employee_id: int | None = Field(default=None, description="Optionally filter by employee ID", gt=0)
    status: Literal["pending", "approved", "rejected", "cancelled"] | None = Field(
        default=None, description="Optionally filter by request status"
    )


class VacationRequestIdArgs(BaseModel):
    request_id: int = Field(description="Numeric vacation request ID", gt=0)
