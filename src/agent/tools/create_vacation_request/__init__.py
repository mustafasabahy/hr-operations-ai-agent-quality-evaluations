from datetime import date
from typing import Any

from langchain.tools import tool

from agent.services.hr_api import HrApiService
from agent.tools.args_schemas import CreateVacationRequestArgs
from agent.tools.common import execute
from agent.tools.create_vacation_request.config import TOOL_DESCRIPTION, TOOL_NAME
from agent.tools.create_vacation_request.formatter import format_result

service = HrApiService()


@tool(TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=CreateVacationRequestArgs)
def create_vacation_request(
    employee_id: int, start_date: date, end_date: date, reason: str | None = None
) -> dict[str, Any]:
    return execute(
        lambda: service.create_vacation_request(
            employee_id=employee_id,
            start_date=start_date.isoformat(),
            end_date=end_date.isoformat(),
            reason=reason,
        ),
        format_result,
    )
