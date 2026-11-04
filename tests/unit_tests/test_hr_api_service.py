import httpx
import pytest

from agent.services.hr_api import HrApiError, HrApiService


def test_service_decodes_successful_response() -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, json={"employee_id": 7, "available_days": 12}, request=request)
    )
    with httpx.Client(transport=transport, base_url="http://hr.test") as client:
        result = HrApiService(client=client).get_vacation_balance(7)
    assert result["available_days"] == 12


def test_service_exposes_api_error_detail() -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(404, json={"detail": "Employee not found"}, request=request)
    )
    with httpx.Client(transport=transport, base_url="http://hr.test") as client:
        with pytest.raises(HrApiError, match="Employee not found") as exc_info:
            HrApiService(client=client).get_employee(99)
    assert exc_info.value.status_code == 404
