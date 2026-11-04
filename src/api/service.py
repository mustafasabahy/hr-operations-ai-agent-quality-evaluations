"""HR business rules and persistence operations."""

import sqlite3
from datetime import UTC, datetime
from typing import Any

from api.database import Database
from api.schemas import EmployeeCreate, EmployeeUpdate, VacationRequestCreate


class HrError(Exception):
    """Base error with an HTTP-friendly status."""

    status_code = 400


class NotFoundError(HrError):
    status_code = 404


class ConflictError(HrError):
    status_code = 409


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _row(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


class HrService:
    """Implement employee and vacation operations."""

    def __init__(self, database: Database) -> None:
        self.database = database

    def create_employee(self, data: EmployeeCreate) -> dict[str, Any]:
        timestamp = _now()
        try:
            with self.database.connection() as connection:
                cursor = connection.execute(
                    """INSERT INTO employees
                    (first_name, last_name, email, job_title, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (data.first_name, data.last_name, str(data.email), data.job_title, timestamp, timestamp),
                )
                employee_id = cursor.lastrowid
                connection.execute(
                    "INSERT INTO vacation_balances (employee_id, available_days) VALUES (?, 0)",
                    (employee_id,),
                )
                return dict(connection.execute("SELECT * FROM employees WHERE id = ?", (employee_id,)).fetchone())
        except sqlite3.IntegrityError as exc:
            raise ConflictError("An employee with this email already exists") from exc

    def list_employees(self, query: str | None, is_active: bool | None) -> list[dict[str, Any]]:
        clauses: list[str] = []
        values: list[Any] = []
        if query:
            clauses.append("(first_name LIKE ? OR last_name LIKE ? OR email LIKE ? OR job_title LIKE ?)")
            pattern = f"%{query}%"
            values.extend([pattern] * 4)
        if is_active is not None:
            clauses.append("is_active = ?")
            values.append(int(is_active))
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        with self.database.connection() as connection:
            rows = connection.execute(f"SELECT * FROM employees{where} ORDER BY id", values).fetchall()
            return [dict(row) for row in rows]

    def get_employee(self, employee_id: int) -> dict[str, Any]:
        with self.database.connection() as connection:
            employee = _row(connection.execute("SELECT * FROM employees WHERE id = ?", (employee_id,)).fetchone())
        if employee is None:
            raise NotFoundError("Employee not found")
        return employee

    def update_employee(self, employee_id: int, data: EmployeeUpdate) -> dict[str, Any]:
        updates = data.model_dump(exclude_unset=True)
        if not updates:
            return self.get_employee(employee_id)
        updates["updated_at"] = _now()
        assignments = ", ".join(f"{name} = ?" for name in updates)
        values = [int(value) if isinstance(value, bool) else str(value) if name == "email" else value for name, value in updates.items()]
        try:
            with self.database.connection() as connection:
                cursor = connection.execute(
                    f"UPDATE employees SET {assignments} WHERE id = ?",
                    [*values, employee_id],
                )
                if cursor.rowcount == 0:
                    raise NotFoundError("Employee not found")
                return dict(connection.execute("SELECT * FROM employees WHERE id = ?", (employee_id,)).fetchone())
        except sqlite3.IntegrityError as exc:
            raise ConflictError("An employee with this email already exists") from exc

    def delete_employee(self, employee_id: int) -> None:
        with self.database.connection() as connection:
            history = connection.execute(
                "SELECT 1 FROM vacation_requests WHERE employee_id = ? LIMIT 1", (employee_id,)
            ).fetchone()
            if history:
                raise ConflictError("Employee has vacation history; deactivate the employee instead")
            cursor = connection.execute("DELETE FROM employees WHERE id = ?", (employee_id,))
            if cursor.rowcount == 0:
                raise NotFoundError("Employee not found")

    def get_balance(self, employee_id: int) -> dict[str, Any]:
        self.get_employee(employee_id)
        with self.database.connection() as connection:
            row = connection.execute(
                "SELECT employee_id, available_days FROM vacation_balances WHERE employee_id = ?", (employee_id,)
            ).fetchone()
            return dict(row)

    def adjust_balance(self, employee_id: int, days: float) -> dict[str, Any]:
        self.get_employee(employee_id)
        with self.database.connection() as connection:
            current = connection.execute(
                "SELECT available_days FROM vacation_balances WHERE employee_id = ?", (employee_id,)
            ).fetchone()["available_days"]
            new_balance = round(float(current) + days, 2)
            if new_balance < 0:
                raise HrError("Vacation balance cannot be negative")
            connection.execute(
                "UPDATE vacation_balances SET available_days = ? WHERE employee_id = ?",
                (new_balance, employee_id),
            )
        return {"employee_id": employee_id, "available_days": new_balance}

    def create_vacation_request(self, data: VacationRequestCreate) -> dict[str, Any]:
        employee = self.get_employee(data.employee_id)
        if not employee["is_active"]:
            raise HrError("Inactive employees cannot request vacation")
        days = float((data.end_date - data.start_date).days + 1)
        timestamp = _now()
        with self.database.connection() as connection:
            overlap = connection.execute(
                """SELECT 1 FROM vacation_requests
                WHERE employee_id = ? AND status IN ('pending', 'approved')
                AND start_date <= ? AND end_date >= ? LIMIT 1""",
                (data.employee_id, data.end_date.isoformat(), data.start_date.isoformat()),
            ).fetchone()
            if overlap:
                raise ConflictError("Vacation request overlaps an existing pending or approved request")
            cursor = connection.execute(
                """INSERT INTO vacation_requests
                (employee_id, start_date, end_date, days, reason, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, 'pending', ?, ?)""",
                (
                    data.employee_id,
                    data.start_date.isoformat(),
                    data.end_date.isoformat(),
                    days,
                    data.reason,
                    timestamp,
                    timestamp,
                ),
            )
            return dict(connection.execute("SELECT * FROM vacation_requests WHERE id = ?", (cursor.lastrowid,)).fetchone())

    def list_vacation_requests(self, employee_id: int | None, status: str | None) -> list[dict[str, Any]]:
        clauses: list[str] = []
        values: list[Any] = []
        if employee_id is not None:
            clauses.append("employee_id = ?")
            values.append(employee_id)
        if status is not None:
            clauses.append("status = ?")
            values.append(status)
        where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
        with self.database.connection() as connection:
            rows = connection.execute(f"SELECT * FROM vacation_requests{where} ORDER BY id", values).fetchall()
            return [dict(row) for row in rows]

    def get_vacation_request(self, request_id: int) -> dict[str, Any]:
        with self.database.connection() as connection:
            request = _row(
                connection.execute("SELECT * FROM vacation_requests WHERE id = ?", (request_id,)).fetchone()
            )
        if request is None:
            raise NotFoundError("Vacation request not found")
        return request

    def transition_request(self, request_id: int, action: str) -> dict[str, Any]:
        with self.database.connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            request = _row(
                connection.execute("SELECT * FROM vacation_requests WHERE id = ?", (request_id,)).fetchone()
            )
            if request is None:
                raise NotFoundError("Vacation request not found")
            status = request["status"]
            if action in {"approved", "rejected"} and status != "pending":
                raise ConflictError("Only pending requests can be approved or rejected")
            if action == "cancelled" and status not in {"pending", "approved"}:
                raise ConflictError("Only pending or approved requests can be cancelled")

            if action == "approved":
                balance = float(
                    connection.execute(
                        "SELECT available_days FROM vacation_balances WHERE employee_id = ?",
                        (request["employee_id"],),
                    ).fetchone()["available_days"]
                )
                if balance < request["days"]:
                    raise HrError("Insufficient vacation balance")
                connection.execute(
                    "UPDATE vacation_balances SET available_days = ? WHERE employee_id = ?",
                    (round(balance - request["days"], 2), request["employee_id"]),
                )
            elif action == "cancelled" and status == "approved":
                connection.execute(
                    """UPDATE vacation_balances SET available_days = available_days + ?
                    WHERE employee_id = ?""",
                    (request["days"], request["employee_id"]),
                )

            connection.execute(
                "UPDATE vacation_requests SET status = ?, updated_at = ? WHERE id = ?",
                (action, _now(), request_id),
            )
            return dict(connection.execute("SELECT * FROM vacation_requests WHERE id = ?", (request_id,)).fetchone())
