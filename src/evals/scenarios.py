"""Scenarios used by the remote HR agent evaluation suite."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ExpectedToolCall:
    """Expected name and arguments for one tool invocation."""

    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class RemoteEvalScenario:
    """One remote agent request and its expected tool calls."""

    name: str
    input: str
    expected_tools: tuple[ExpectedToolCall, ...]


@dataclass(frozen=True)
class RemoteConversationScenario:
    """A stateful remote conversation and its intended outcome."""

    name: str
    user_turns: tuple[str, ...]
    expected_outcome: str


BASIC_SCENARIOS = [
    RemoteEvalScenario(
        name="list-active-employees",
        input="List only the active employees.",
        expected_tools=(ExpectedToolCall("list_employees", {"is_active": True}),),
    ),
    RemoteEvalScenario(
        name="get-employee-by-id",
        input="Get the details for employee ID 1.",
        expected_tools=(ExpectedToolCall("get_employee", {"employee_id": 1}),),
    ),
    RemoteEvalScenario(
        name="get-vacation-balance",
        input="Show the vacation balance for employee ID 1.",
        expected_tools=(
            ExpectedToolCall("get_vacation_balance", {"employee_id": 1}),
        ),
    ),
    RemoteEvalScenario(
        name="list-pending-vacation-requests",
        input="List all pending vacation requests.",
        expected_tools=(
            ExpectedToolCall("list_vacation_requests", {"status": "pending"}),
        ),
    ),
    RemoteEvalScenario(
        name="search-employee-by-name",
        input="Search for the employee Ethan Rivera.",
        expected_tools=(
            ExpectedToolCall("list_employees", {"query": "Ethan Rivera"}),
        ),
    ),
]


MEDIUM_SCENARIOS = [
    RemoteEvalScenario(
        name="list-active-employees-and-pending-requests",
        input="List active employees and also list all pending vacation requests.",
        expected_tools=(
            ExpectedToolCall("list_employees", {"is_active": True}),
            ExpectedToolCall("list_vacation_requests", {"status": "pending"}),
        ),
    ),
    RemoteEvalScenario(
        name="list-inactive-employees-and-approved-requests",
        input="List inactive employees and also list approved vacation requests.",
        expected_tools=(
            ExpectedToolCall("list_employees", {"is_active": False}),
            ExpectedToolCall("list_vacation_requests", {"status": "approved"}),
        ),
    ),
]


HARD_SCENARIOS = [
    RemoteConversationScenario(
        name="follow-up-expands-hr-report",
        user_turns=(
            "List active employees.",
            "Now also list all pending vacation requests.",
        ),
        expected_outcome=(
            "Across the conversation, the assistant lists active employees and pending "
            "vacation requests."
        ),
    )
]
