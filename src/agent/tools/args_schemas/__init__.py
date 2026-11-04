"""Explicit Pydantic argument schemas for HR tools."""

from agent.tools.args_schemas.employees import (
    AdjustVacationBalanceArgs,
    CreateEmployeeArgs,
    EmployeeIdArgs,
    ListEmployeesArgs,
    UpdateEmployeeArgs,
)
from agent.tools.args_schemas.vacations import (
    CreateVacationRequestArgs,
    ListVacationRequestsArgs,
    VacationRequestIdArgs,
)

__all__ = [
    "AdjustVacationBalanceArgs",
    "CreateEmployeeArgs",
    "CreateVacationRequestArgs",
    "EmployeeIdArgs",
    "ListEmployeesArgs",
    "ListVacationRequestsArgs",
    "UpdateEmployeeArgs",
    "VacationRequestIdArgs",
]
