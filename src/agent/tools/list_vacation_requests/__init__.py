from typing import Any, Literal

from langchain.tools import tool

from agent.services.hr_api import HrApiService
from agent.tools.args_schemas import ListVacationRequestsArgs
from agent.tools.common import execute
from agent.tools.list_vacation_requests.config import TOOL_DESCRIPTION, TOOL_NAME
from agent.tools.list_vacation_requests.formatter import format_result

service = HrApiService()


@tool(TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=ListVacationRequestsArgs)
def list_vacation_requests(
    employee_id: int | None = None,
    status: Literal["pending", "approved", "rejected", "cancelled"] | None = None,
) -> dict[str, Any]:
    return execute(lambda: service.list_vacation_requests(employee_id=employee_id, status=status), format_result)
