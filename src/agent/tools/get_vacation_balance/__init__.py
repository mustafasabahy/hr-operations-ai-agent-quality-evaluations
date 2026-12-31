from typing import Any

from langchain.tools import tool

from agent.services.hr_api import HrApiService
from agent.tools.args_schemas import EmployeeIdArgs
from agent.tools.common import execute
from agent.tools.get_vacation_balance.config import TOOL_DESCRIPTION, TOOL_NAME
from agent.tools.get_vacation_balance.formatter import format_result

service = HrApiService()


@tool(TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=EmployeeIdArgs)
def get_vacation_balance(employee_id: int) -> dict[str, Any]:
    return execute(lambda: service.get_vacation_balance(employee_id), format_result)
