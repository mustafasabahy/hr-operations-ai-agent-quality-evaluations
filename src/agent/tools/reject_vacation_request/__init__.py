from typing import Any

from langchain.tools import tool

from agent.services.hr_api import HrApiService
from agent.tools.args_schemas import VacationRequestIdArgs
from agent.tools.common import execute
from agent.tools.reject_vacation_request.config import TOOL_DESCRIPTION, TOOL_NAME
from agent.tools.reject_vacation_request.formatter import format_result

service = HrApiService()


@tool(TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=VacationRequestIdArgs)
def reject_vacation_request(request_id: int) -> dict[str, Any]:
    return execute(lambda: service.transition_vacation_request(request_id, "reject"), format_result)
