from typing import Any

from langchain.tools import tool

from agent.services.hr_api import HrApiService
from agent.tools.args_schemas import CreateEmployeeArgs
from agent.tools.common import execute
from agent.tools.create_employee.config import TOOL_DESCRIPTION, TOOL_NAME
from agent.tools.create_employee.formatter import format_result

service = HrApiService()


@tool(TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=CreateEmployeeArgs)
def create_employee(first_name: str, last_name: str, email: str, job_title: str | None = None) -> dict[str, Any]:
    return execute(
        lambda: service.create_employee(
            first_name=first_name, last_name=last_name, email=email, job_title=job_title
        ),
        format_result,
    )
