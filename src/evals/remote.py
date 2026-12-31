"""Helpers for evaluating the deployed LangGraph agent."""

import os
from pathlib import Path
from typing import Any

from deepeval.test_case import ConversationalTestCase, LLMTestCase, ToolCall, Turn
from dotenv import load_dotenv
from langgraph.pregel.remote import RemoteGraph

from evals.scenarios import RemoteConversationScenario, RemoteEvalScenario


def build_remote_graph() -> RemoteGraph:
    """Build a client for the configured LangGraph deployment."""
    load_dotenv(Path.cwd() / ".env", override=False)
    url = os.getenv("LANGGRAPH_DEPLOYMENT_URL")
    if not url:
        raise RuntimeError("LANGGRAPH_DEPLOYMENT_URL is required for remote evals")

    return RemoteGraph(
        os.getenv("LANGGRAPH_ASSISTANT_ID", "hr_agent"),
        url=url,
        api_key=os.getenv("LANGSMITH_API_KEY"),
    )


def _message_value(message: Any, key: str, default: Any) -> Any:
    if isinstance(message, dict):
        return message.get(key, default)
    return getattr(message, key, default)


def _content_as_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return str(content) if content is not None else ""


def _canonical_arguments(arguments: Any) -> Any:
    if isinstance(arguments, dict):
        return {key: value for key, value in arguments.items() if value is not None}
    return arguments


def _tool_calls(message: Any) -> list[ToolCall]:
    calls = _message_value(message, "tool_calls", []) or []
    result: list[ToolCall] = []
    for call in calls:
        arguments = _message_value(call, "args", None)
        if arguments is None:
            arguments = _message_value(call, "input_parameters", {})
        result.append(
            ToolCall(
                name=_message_value(call, "name", ""),
                input_parameters=_canonical_arguments(arguments) or {},
            )
        )
    return result


def _message_role(message: Any) -> str | None:
    role: str | None = _message_value(message, "role", None)
    if role is None:
        role = _message_value(message, "type", None)
    if role is None:
        return None
    return {"human": "user", "ai": "assistant"}.get(role, role)


def result_to_test_case(
    scenario: RemoteEvalScenario,
    result: dict[str, Any],
) -> LLMTestCase:
    """Convert RemoteGraph state into a DeepEval tool-calling test case."""
    tools_called: list[ToolCall] = []
    actual_output = ""

    for message in result.get("messages", []):
        content = _content_as_text(_message_value(message, "content", ""))
        tool_calls = _tool_calls(message)

        if content and not tool_calls:
            actual_output = content

        tools_called.extend(tool_calls)

    expected_tools = [
        ToolCall(
            name=tool.name,
            input_parameters=_canonical_arguments(tool.arguments),
        )
        for tool in scenario.expected_tools
    ]
    return LLMTestCase(
        name=scenario.name,
        input=scenario.input,
        actual_output=actual_output,
        tools_called=tools_called,
        expected_tools=expected_tools,
    )


def result_to_conversation_test_case(
    scenario: RemoteConversationScenario,
    result: dict[str, Any],
) -> ConversationalTestCase:
    """Convert complete remote thread state into a DeepEval conversation."""
    turns: list[Turn] = []
    pending_tools: list[ToolCall] = []

    for message in result.get("messages", []):
        role = _message_role(message)
        content = _content_as_text(_message_value(message, "content", ""))

        if role == "user":
            turns.append(Turn(role="user", content=content))
            pending_tools = []
        elif role == "assistant":
            pending_tools.extend(_tool_calls(message))
            if content:
                turns.append(
                    Turn(
                        role="assistant",
                        content=content,
                        tools_called=list(pending_tools) or None,
                    )
                )
                pending_tools = []

    return ConversationalTestCase(
        name=scenario.name,
        turns=turns,
        expected_outcome=scenario.expected_outcome,
    )
