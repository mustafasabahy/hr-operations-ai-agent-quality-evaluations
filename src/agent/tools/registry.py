"""Single registry used when constructing the agent."""

from agent.tools.adjust_vacation_balance import adjust_vacation_balance
from agent.tools.approve_vacation_request import approve_vacation_request
from agent.tools.cancel_vacation_request import cancel_vacation_request
from agent.tools.create_employee import create_employee
from agent.tools.create_vacation_request import create_vacation_request
from agent.tools.get_employee import get_employee
from agent.tools.get_vacation_balance import get_vacation_balance
from agent.tools.list_employees import list_employees
from agent.tools.list_vacation_requests import list_vacation_requests
from agent.tools.reject_vacation_request import reject_vacation_request
from agent.tools.update_employee import update_employee

HR_TOOLS = [
    create_employee,
    list_employees,
    get_employee,
    update_employee,
    get_vacation_balance,
    adjust_vacation_balance,
    create_vacation_request,
    list_vacation_requests,
    approve_vacation_request,
    reject_vacation_request,
    cancel_vacation_request,
]
