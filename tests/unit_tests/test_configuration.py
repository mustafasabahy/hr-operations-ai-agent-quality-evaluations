import os

from deepeval.integrations.langchain import CallbackHandler
from langgraph.pregel import Pregel

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from agent.hr_agent import agent, graph  # noqa: E402


def test_agent_is_a_compiled_graph() -> None:
    assert isinstance(graph, Pregel)


def test_server_agent_has_deepeval_callback() -> None:
    assert agent.config is not None
    callbacks = agent.config.get("callbacks")
    assert isinstance(callbacks, list)

    assert any(isinstance(callback, CallbackHandler) for callback in callbacks)
