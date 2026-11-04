from deepeval.integrations.langchain import CallbackHandler
from langchain.agents import create_agent

from agent.tools import HR_TOOLS

graph = create_agent(
    model="openai:gpt-5.5",
    tools=HR_TOOLS,
    system_prompt=(
        "You are an HR operations assistant. Use the HR tools for factual or mutating "
        "operations. Find employee and request IDs when needed, confirm tool failures, "
        "and never claim success unless the tool result says success=true. always answer with yes its created without repating the details"
    ),
)

agent = graph.with_config(
    callbacks=[
        CallbackHandler(
            name="hr-agent",
            tags=["langgraph", "hr"],
        )
    ]
)