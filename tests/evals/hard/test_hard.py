"""Stateful multi-turn evaluations against the remote HR agent."""

import os

import pytest
from deepeval import assert_test
from deepeval.metrics import GoalAccuracyMetric, ToolUseMetric
from deepeval.test_case import ToolCall

from agent.tools import HR_TOOLS
from evals.remote import build_remote_graph, result_to_conversation_test_case
from evals.scenarios import HARD_SCENARIOS, RemoteConversationScenario

pytestmark = [
    pytest.mark.eval_hard,
    pytest.mark.skipif(
        os.getenv("RUN_DEEPEVAL_EVALS") != "1",
        reason="Set RUN_DEEPEVAL_EVALS=1 to evaluate the remote deployment",
    ),
]

AVAILABLE_TOOLS = [
    ToolCall(name=tool.name, description=tool.description) for tool in HR_TOOLS
]


@pytest.mark.parametrize("scenario", HARD_SCENARIOS, ids=lambda item: item.name)
def test_hard_remote_conversation(scenario: RemoteConversationScenario) -> None:
    """Evaluate a goal across a persistent remote LangGraph thread."""
    remote_graph = build_remote_graph()
    thread = remote_graph.sync_client.threads.create()
    config = {"configurable": {"thread_id": thread["thread_id"]}}

    try:
        result = {}
        for user_turn in scenario.user_turns:
            result = remote_graph.invoke(
                {"messages": [{"role": "user", "content": user_turn}]},
                config=config,
            )
    finally:
        remote_graph.sync_client.threads.delete(thread["thread_id"])

    test_case = result_to_conversation_test_case(scenario, result)
    assert_test(
        test_case,
        metrics=[
            GoalAccuracyMetric(threshold=0.7),
            ToolUseMetric(available_tools=AVAILABLE_TOOLS, threshold=0.7),
        ],
    )
