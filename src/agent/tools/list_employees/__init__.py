from typing import Any

from langchain.tools import tool

from agent.services.hr_api import HrApiService
from agent.tools.args_schemas import ListEmployeesArgs
from agent.tools.common import execute
from agent.tools.list_employees.config import TOOL_DESCRIPTION, TOOL_NAME
from agent.tools.list_employees.formatter import format_result

service = HrApiService()


@tool(TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=ListEmployeesArgs)
def list_employees(query: str | None = None, is_active: bool | None = None) -> dict[str, Any]:
    return execute(lambda: service.list_employees(query=query, is_active=is_active), format_result)
