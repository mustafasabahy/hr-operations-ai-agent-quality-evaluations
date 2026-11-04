def format_result(payload: list[dict]) -> dict:
    return {"success": True, "count": len(payload), "employees": payload}
