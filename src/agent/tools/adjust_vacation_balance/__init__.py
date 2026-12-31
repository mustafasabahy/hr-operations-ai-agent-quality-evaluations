from typing import Any

from langchain.tools import tool

from agent.services.hr_api import HrApiService
from agent.tools.adjust_vacation_balance.config import TOOL_DESCRIPTION, TOOL_NAME
from agent.tools.adjust_vacation_balance.formatter import format_result
from agent.tools.args_schemas import AdjustVacationBalanceArgs
from agent.tools.common import execute

service = HrApiService()


@tool(TOOL_NAME, description=TOOL_DESCRIPTION, args_schema=AdjustVacationBalanceArgs)
def adjust_vacation_balance(employee_id: int, days: float, reason: str | None = None) -> dict[str, Any]:
    return execute(lambda: service.adjust_vacation_balance(employee_id, days, reason), format_result)
