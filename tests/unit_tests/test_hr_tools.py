from agent.tools import HR_TOOLS

EXPECTED_TOOL_NAMES = {
    "create_employee",
    "list_employees",
    "get_employee",
    "update_employee",
    "get_vacation_balance",
    "adjust_vacation_balance",
    "create_vacation_request",
    "list_vacation_requests",
    "approve_vacation_request",
    "reject_vacation_request",
    "cancel_vacation_request",
}


def test_all_tools_have_explicit_metadata_and_schemas() -> None:
    assert {tool.name for tool in HR_TOOLS} == EXPECTED_TOOL_NAMES
    for tool in HR_TOOLS:
        assert tool.description
        assert tool.args_schema is not None
        assert tool.get_input_jsonschema()["type"] == "object"


def test_tool_errors_are_returned_as_structured_results(monkeypatch) -> None:
    from agent.tools.get_employee import get_employee, service

    def unavailable(_: int) -> dict:
        raise RuntimeError("connection refused")

    monkeypatch.setattr(service, "get_employee", unavailable)
    result = get_employee.invoke({"employee_id": 1})
    assert result["success"] is False
    assert "unavailable" in result["error"]
