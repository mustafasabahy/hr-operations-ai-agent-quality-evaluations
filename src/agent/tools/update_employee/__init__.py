from typing import Any

from langchain.tools import tool

from agent.services.hr_api import HrApiService
from agent.tools.args_schemas import UpdateEmployeeArgs
from agent.tools.common import execute
from agent.tools.update_employee.config import TOOL_DESCRIPTION, TOOL_NAME
from agent.tools.update_employee.formatter import format_result

service = HrApiService()


@tool(TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=UpdateEmployeeArgs)
def update_employee(
    employee_id: int,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    job_title: str | None = None,
    is_active: bool | None = None,
) -> dict[str, Any]:
    return execute(
        lambda: service.update_employee(
            employee_id,
            first_name=first_name,
            last_name=last_name,
            email=email,
            job_title=job_title,
            is_active=is_active,
        ),
        format_result,
    )
