"""Shared execution behavior for API-backed tools."""

from collections.abc import Callable
from typing import Any

from agent.services.hr_api import HrApiError


def execute(call: Callable[[], Any], formatter: Callable[[Any], dict[str, Any]]) -> dict[str, Any]:
    """Run an API call and provide the model with a structured result."""
    try:
        return formatter(call())
    except HrApiError as exc:
        return {"success": False, "status_code": exc.status_code, "error": exc.detail}
    except Exception as exc:
        return {"success": False, "error": f"HR API is unavailable: {exc}"}
