"""Employee-related tool argument schemas."""

from pydantic import BaseModel, EmailStr, Field


class CreateEmployeeArgs(BaseModel):
    first_name: str = Field(description="Employee's first name", min_length=1)
    last_name: str = Field(description="Employee's last name", min_length=1)
    email: EmailStr = Field(description="Unique work email address")
    job_title: str | None = Field(default=None, description="Employee's job title")


class ListEmployeesArgs(BaseModel):
    query: str | None = Field(default=None, description="Optional name, email, or job-title search")
    is_active: bool | None = Field(default=None, description="Optionally filter active or inactive employees")


class EmployeeIdArgs(BaseModel):
    employee_id: int = Field(description="Numeric employee ID", gt=0)


class UpdateEmployeeArgs(EmployeeIdArgs):
    first_name: str | None = Field(default=None, description="New first name", min_length=1)
    last_name: str | None = Field(default=None, description="New last name", min_length=1)
    email: EmailStr | None = Field(default=None, description="New unique work email")
    job_title: str | None = Field(default=None, description="New job title")
    is_active: bool | None = Field(default=None, description="Whether the employee is active")


class AdjustVacationBalanceArgs(EmployeeIdArgs):
    days: float = Field(description="Days to add; use a negative number to deduct", gt=-366, le=366)
    reason: str | None = Field(default=None, description="Reason for the manual adjustment")
