"""HTTP request and response schemas."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator


class EmployeeCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    job_title: str | None = Field(default=None, max_length=150)


class EmployeeUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=100)
    last_name: str | None = Field(default=None, min_length=1, max_length=100)
    email: EmailStr | None = None
    job_title: str | None = Field(default=None, max_length=150)
    is_active: bool | None = None


class Employee(EmployeeCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime


class VacationAdjustment(BaseModel):
    days: float = Field(gt=-366, le=366)
    reason: str | None = Field(default=None, max_length=300)

    @model_validator(mode="after")
    def days_cannot_be_zero(self) -> "VacationAdjustment":
        if self.days == 0:
            raise ValueError("days must not be zero")
        return self


class VacationBalance(BaseModel):
    employee_id: int
    available_days: float


VacationStatus = Literal["pending", "approved", "rejected", "cancelled"]


class VacationRequestCreate(BaseModel):
    employee_id: int = Field(gt=0)
    start_date: date
    end_date: date
    reason: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def dates_are_ordered(self) -> "VacationRequestCreate":
        if self.end_date < self.start_date:
            raise ValueError("end_date must be on or after start_date")
        return self


class VacationRequest(VacationRequestCreate):
    id: int
    days: float
    status: VacationStatus
    created_at: datetime
    updated_at: datetime
