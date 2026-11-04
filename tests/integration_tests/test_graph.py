import os
from typing import Any

import pytest

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from agent import graph  # noqa: E402

pytestmark = [
    pytest.mark.anyio,
    pytest.mark.skipif(
        os.environ.get("RUN_INTEGRATION_TESTS") != "1",
        reason="Set RUN_INTEGRATION_TESTS=1 with real OpenAI/LangSmith credentials",
    ),
]


@pytest.mark.langsmith
async def test_agent_simple_passthrough() -> None:
    inputs: Any = {"messages": [{"role": "user", "content": "Say hello."}]}
    res = await graph.ainvoke(inputs)
    assert res["messages"][-1].content
