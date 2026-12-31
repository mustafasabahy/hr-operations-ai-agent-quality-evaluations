from typing import Any


def format_result(payload: list[dict[str, Any]]) -> dict[str, Any]:
    return {"success": True, "count": len(payload), "vacation_requests": payload}
