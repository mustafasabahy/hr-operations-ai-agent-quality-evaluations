from typing import Any


def format_result(payload: dict[str, Any]) -> dict[str, Any]:
    return {"success": True, "vacation_balance": payload}
