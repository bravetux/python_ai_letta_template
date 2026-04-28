"""Letta client factory."""

from letta_client import Letta

from {{ project_slug_underscore }}.config import get_settings


def build_llm() -> Letta:
    s = get_settings()
    return Letta(base_url=s.letta_base_url, token=s.letta_token)
