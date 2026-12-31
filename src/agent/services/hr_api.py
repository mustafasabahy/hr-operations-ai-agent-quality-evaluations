"""HTTP client used by HR agent tools."""

import os
from typing import Any, cast

import httpx


class HrApiError(Exception):
    """Represent a useful error returned by the HR API."""

    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


class HrApiService:
    """Expose typed convenience methods over the HR HTTP API."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float = 10.0,
        client: httpx.Client | None = None,
    ) -> None:
        resolved_base_url = base_url or os.getenv("HR_API_BASE_URL") or "http://127.0.0.1:8000"
        self.base_url = resolved_base_url.rstrip("/")
        self.timeout = timeout
        self.client = client

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        if self.client is not None:
            response = self.client.request(method, path, **kwargs)
        else:
            response = httpx.request(
                method,
                f"{self.base_url}{path}",
                timeout=self.timeout,
                **kwargs,
            )
        if response.is_error:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text
            raise HrApiError(response.status_code, str(detail))
        if response.status_code == 204:
            return None
        return response.json()

    def create_employee(self, **data: Any) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("POST", "/employees", json=data))

    def list_employees(self, **filters: Any) -> list[dict[str, Any]]:
        return cast(
            list[dict[str, Any]],
            self._request(
                "GET", "/employees", params={k: v for k, v in filters.items() if v is not None}
            ),
        )

    def get_employee(self, employee_id: int) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("GET", f"/employees/{employee_id}"))

    def update_employee(self, employee_id: int, **data: Any) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "PATCH", f"/employees/{employee_id}", json={k: v for k, v in data.items() if v is not None}
            ),
        )

    def get_vacation_balance(self, employee_id: int) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("GET", f"/employees/{employee_id}/vacation-balance"))

    def adjust_vacation_balance(self, employee_id: int, days: float, reason: str | None) -> dict[str, Any]:
        return cast(
            dict[str, Any],
            self._request(
                "POST",
                f"/employees/{employee_id}/vacation-adjustments",
                json={"days": days, "reason": reason},
            ),
        )

    def create_vacation_request(self, **data: Any) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("POST", "/vacation-requests", json=data))

    def list_vacation_requests(self, **filters: Any) -> list[dict[str, Any]]:
        return cast(
            list[dict[str, Any]],
            self._request(
                "GET", "/vacation-requests", params={k: v for k, v in filters.items() if v is not None}
            ),
        )

    def transition_vacation_request(self, request_id: int, action: str) -> dict[str, Any]:
        return cast(dict[str, Any], self._request("POST", f"/vacation-requests/{request_id}/{action}"))
