"""Letta researcher — created against a running Letta server, with tools registered."""

from letta_client import Letta

from {{ project_slug_underscore }}.config import get_settings
from {{ project_slug_underscore }}.config.llm_client import build_llm
from {{ project_slug_underscore }}.config.prompts import RESEARCHER_PROMPT
from {{ project_slug_underscore }}.tools.example_tools import calculator, web_search


def _model_handle() -> str:
    s = get_settings()
    if s.llm_provider == "anthropic":
        return f"anthropic/{s.model_id}"
    if s.llm_provider == "openai":
        return f"openai/{s.openai_model_id}"
    if s.llm_provider == "bedrock":
        return f"bedrock/{s.bedrock_model_id}"
    raise ValueError(f"Unsupported provider: {s.llm_provider}")


def build_researcher() -> tuple[Letta, str]:
    client: Letta = build_llm()
    web_tool = client.tools.upsert_from_function(func=web_search)
    calc_tool = client.tools.upsert_from_function(func=calculator)
    agent = client.agents.create(
        name="researcher",
        memory_blocks=[{"label": "human", "value": "User"},
                       {"label": "persona", "value": RESEARCHER_PROMPT}],
        tool_ids=[web_tool.id, calc_tool.id],
        model=_model_handle(),
        embedding="letta/letta-free",
    )
    return client, agent.id
