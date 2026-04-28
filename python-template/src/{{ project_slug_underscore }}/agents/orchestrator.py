"""Letta orchestrator — sends the user query to the persistent researcher agent."""

from typing import Callable

from {{ project_slug_underscore }}.agents.example_agent import build_researcher


def build_orchestrator() -> Callable[[str], str]:
    client, agent_id = build_researcher()

    def run(query: str) -> str:
        response = client.agents.messages.create(
            agent_id=agent_id,
            messages=[{"role": "user", "content": query}],
        )
        for msg in reversed(response.messages):
            if getattr(msg, "message_type", None) == "assistant_message":
                return str(getattr(msg, "content", ""))
        return ""

    return run
