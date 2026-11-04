"""Multi-tool evaluations against the remote HR agent."""

import os

import pytest
from deepeval import assert_test
from deepeval.metrics import ArgumentCorrectnessMetric, ToolCorrectnessMetric
from deepeval.test_case import ToolCallParams

from evals.remote import build_remote_graph, result_to_test_case
from evals.scenarios import MEDIUM_SCENARIOS, RemoteEvalScenario

pytestmark = [
    pytest.mark.eval_medium,
    pytest.mark.skipif(
        os.getenv("RUN_DEEPEVAL_EVALS") != "1",
        reason="Set RUN_DEEPEVAL_EVALS=1 to evaluate the remote deployment",
    ),
]


@pytest.mark.parametrize("scenario", MEDIUM_SCENARIOS, ids=lambda item: item.name)
def test_medium_remote_tool_selection(scenario: RemoteEvalScenario) -> None:
    """Check the exact set of tools and arguments for a multi-intent request."""
    result = build_remote_graph().invoke(
        {"messages": [{"role": "user", "content": scenario.input}]}
    )
    test_case = result_to_test_case(scenario, result)

    assert_test(
        test_case,
        metrics=[
            ToolCorrectnessMetric(
                threshold=1,
                evaluation_params=[ToolCallParams.INPUT_PARAMETERS],
                should_exact_match=True,
            ),
            ArgumentCorrectnessMetric(threshold=0.7),
        ],
    )
