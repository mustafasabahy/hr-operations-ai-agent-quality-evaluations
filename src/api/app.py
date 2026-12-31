"""FastAPI application for the demo HR system."""

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query, Request, Response, status
from fastapi.responses import JSONResponse

from api.database import Database
from api.schemas import (
    Employee,
    EmployeeCreate,
    EmployeeUpdate,
    VacationAdjustment,
    VacationBalance,
    VacationRequest,
    VacationRequestCreate,
    VacationStatus,
)
from api.service import HrError, HrService


def create_app(database_path: str | Path | None = None) -> FastAPI:
    resolved_database_path = database_path or os.getenv("HR_DATABASE_PATH") or "data/hr.db"
    database = Database(resolved_database_path)
    service = HrService(database)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        database.initialize()
        yield

    application = FastAPI(title="HR Agent Demo API", version="0.1.0", lifespan=lifespan)
    application.state.hr_service = service

    @application.exception_handler(HrError)
    async def handle_hr_error(_: Request, exc: HrError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.post("/employees", response_model=Employee, status_code=status.HTTP_201_CREATED)
    def create_employee(data: EmployeeCreate) -> dict[str, Any]:
        return service.create_employee(data)

    @application.get("/employees", response_model=list[Employee])
    def list_employees(query: str | None = None, is_active: bool | None = None) -> list[dict[str, Any]]:
        return service.list_employees(query, is_active)

    @application.get("/employees/{employee_id}", response_model=Employee)
    def get_employee(employee_id: int) -> dict[str, Any]:
        return service.get_employee(employee_id)

    @application.patch("/employees/{employee_id}", response_model=Employee)
    def update_employee(employee_id: int, data: EmployeeUpdate) -> dict[str, Any]:
        return service.update_employee(employee_id, data)

    @application.delete("/employees/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_employee(employee_id: int) -> Response:
        service.delete_employee(employee_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    @application.get("/employees/{employee_id}/vacation-balance", response_model=VacationBalance)
    def get_balance(employee_id: int) -> dict[str, Any]:
        return service.get_balance(employee_id)

    @application.post("/employees/{employee_id}/vacation-adjustments", response_model=VacationBalance)
    def adjust_balance(employee_id: int, data: VacationAdjustment) -> dict[str, Any]:
        return service.adjust_balance(employee_id, data.days)

    @application.post("/vacation-requests", response_model=VacationRequest, status_code=status.HTTP_201_CREATED)
    def create_vacation_request(data: VacationRequestCreate) -> dict[str, Any]:
        return service.create_vacation_request(data)

    @application.get("/vacation-requests", response_model=list[VacationRequest])
    def list_vacation_requests(
        employee_id: int | None = None,
        request_status: VacationStatus | None = Query(default=None, alias="status"),
    ) -> list[dict[str, Any]]:
        return service.list_vacation_requests(employee_id, request_status)

    @application.get("/vacation-requests/{request_id}", response_model=VacationRequest)
    def get_vacation_request(request_id: int) -> dict[str, Any]:
        return service.get_vacation_request(request_id)

    @application.post("/vacation-requests/{request_id}/approve", response_model=VacationRequest)
    def approve_vacation_request(request_id: int) -> dict[str, Any]:
        return service.transition_request(request_id, "approved")

    @application.post("/vacation-requests/{request_id}/reject", response_model=VacationRequest)
    def reject_vacation_request(request_id: int) -> dict[str, Any]:
        return service.transition_request(request_id, "rejected")

    @application.post("/vacation-requests/{request_id}/cancel", response_model=VacationRequest)
    def cancel_vacation_request(request_id: int) -> dict[str, Any]:
        return service.transition_request(request_id, "cancelled")

    return application


app = create_app()
