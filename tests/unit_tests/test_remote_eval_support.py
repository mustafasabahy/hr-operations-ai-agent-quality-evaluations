import pytest
from langchain_core.messages import AIMessage, ToolMessage

from evals.remote import (
    build_remote_graph,
    result_to_conversation_test_case,
    result_to_test_case,
)
from evals.scenarios import (
    ExpectedToolCall,
    RemoteConversationScenario,
    RemoteEvalScenario,
)


def test_build_remote_graph_requires_a_deployment_url(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    monkeypatch.delenv("LANGGRAPH_DEPLOYMENT_URL", raising=False)
    monkeypatch.chdir(tmp_path)

    with pytest.raises(
        RuntimeError,
        match="LANGGRAPH_DEPLOYMENT_URL is required for remote evals",
    ):
        build_remote_graph()


def test_build_remote_graph_loads_configuration_from_dotenv(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path,
) -> None:
    monkeypatch.delenv("LANGGRAPH_DEPLOYMENT_URL", raising=False)
    monkeypatch.delenv("LANGGRAPH_ASSISTANT_ID", raising=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(
        "LANGGRAPH_DEPLOYMENT_URL=http://remote-agent.test\n"
        "LANGGRAPH_ASSISTANT_ID=deployed-hr-agent\n"
    )

    remote_graph = build_remote_graph()

    assert remote_graph.assistant_id == "deployed-hr-agent"


def test_result_to_test_case_extracts_tool_arguments_and_final_answer() -> None:
    scenario = RemoteEvalScenario(
        name="vacation balance",
        input="Show the vacation balance for employee 7.",
        expected_tools=(
            ExpectedToolCall("get_vacation_balance", {"employee_id": 7}),
        ),
    )
    result = {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "get_vacation_balance",
                        "args": {"employee_id": 7},
                        "id": "call-1",
                        "type": "tool_call",
                    }
                ],
            ),
            ToolMessage(content='{"available_days": 12}', tool_call_id="call-1"),
            AIMessage(content="Employee 7 has 12 vacation days available."),
        ]
    }

    test_case = result_to_test_case(scenario, result)

    assert test_case.input == scenario.input
    assert test_case.actual_output == "Employee 7 has 12 vacation days available."
    assert len(test_case.tools_called) == 1
    assert test_case.tools_called[0].name == "get_vacation_balance"
    assert test_case.tools_called[0].input_parameters == {"employee_id": 7}
    assert test_case.expected_tools[0].name == "get_vacation_balance"
    assert test_case.expected_tools[0].input_parameters == {"employee_id": 7}


def test_result_to_test_case_accepts_serialized_remote_messages() -> None:
    scenario = RemoteEvalScenario(
        name="active employees",
        input="List active employees.",
        expected_tools=(ExpectedToolCall("list_employees", {"is_active": True}),),
    )
    result = {
        "messages": [
            {
                "type": "ai",
                "content": "",
                "tool_calls": [
                    {
                        "name": "list_employees",
                        "args": {"is_active": True},
                        "id": "call-2",
                    }
                ],
            },
            {
                "type": "ai",
                "content": "There are three active employees.",
                "tool_calls": [],
            },
        ]
    }

    test_case = result_to_test_case(scenario, result)

    assert test_case.actual_output == "There are three active employees."
    assert test_case.tools_called[0].name == "list_employees"
    assert test_case.tools_called[0].input_parameters == {"is_active": True}


def test_result_to_test_case_ignores_omitted_optional_arguments() -> None:
    scenario = RemoteEvalScenario(
        name="employee search",
        input="Search for Ethan Rivera.",
        expected_tools=(
            ExpectedToolCall("list_employees", {"query": "Ethan Rivera"}),
        ),
    )
    result = {
        "messages": [
            {
                "type": "ai",
                "content": "",
                "tool_calls": [
                    {
                        "name": "list_employees",
                        "args": {"query": "Ethan Rivera", "is_active": None},
                    }
                ],
            },
            {"type": "ai", "content": "Employee found.", "tool_calls": []},
        ]
    }

    test_case = result_to_test_case(scenario, result)

    assert test_case.tools_called[0].input_parameters == {"query": "Ethan Rivera"}


def test_result_to_test_case_preserves_expected_tool_order() -> None:
    scenario = RemoteEvalScenario(
        name="employee balance lookup",
        input="Find Ethan Rivera and show his vacation balance.",
        expected_tools=(
            ExpectedToolCall("list_employees", {"query": "Ethan Rivera"}),
            ExpectedToolCall("get_vacation_balance", {"employee_id": 1}),
        ),
    )
    result = {
        "messages": [
            {
                "type": "ai",
                "content": "",
                "tool_calls": [
                    {
                        "name": "list_employees",
                        "args": {"query": "Ethan Rivera"},
                    }
                ],
            },
            {
                "type": "ai",
                "content": "",
                "tool_calls": [
                    {
                        "name": "get_vacation_balance",
                        "args": {"employee_id": 1},
                    }
                ],
            },
            {"type": "ai", "content": "Ethan has 12 days.", "tool_calls": []},
        ]
    }

    test_case = result_to_test_case(scenario, result)

    assert [tool.name for tool in test_case.expected_tools] == [
        "list_employees",
        "get_vacation_balance",
    ]


def test_result_to_conversation_test_case_groups_tools_with_assistant_turn() -> None:
    scenario = RemoteConversationScenario(
        name="clarify employee then check balance",
        user_turns=(
            "I need to check a vacation balance.",
            "The employee is Lena Brooks.",
        ),
        expected_outcome="The assistant reports Lena Brooks's vacation balance.",
    )
    result = {
        "messages": [
            {"type": "human", "content": scenario.user_turns[0]},
            {"type": "ai", "content": "Which employee?", "tool_calls": []},
            {"type": "human", "content": scenario.user_turns[1]},
            {
                "type": "ai",
                "content": "",
                "tool_calls": [
                    {
                        "name": "list_employees",
                        "args": {"query": "Lena Brooks"},
                    }
                ],
            },
            {
                "type": "ai",
                "content": "",
                "tool_calls": [
                    {
                        "name": "get_vacation_balance",
                        "args": {"employee_id": 2},
                    }
                ],
            },
            {"type": "ai", "content": "Lena has 10 days.", "tool_calls": []},
        ]
    }

    test_case = result_to_conversation_test_case(scenario, result)

    assert [turn.role for turn in test_case.turns] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]
    assert [tool.name for tool in test_case.turns[-1].tools_called] == [
        "list_employees",
        "get_vacation_balance",
    ]
    assert test_case.expected_outcome == scenario.expected_outcome
