"""
Thin LLM client wrapper around Anthropic's API.

Centralizing this keeps model choice, retry logic, and structured-output
parsing in one place instead of scattered across agents.
"""
from __future__ import annotations

import json
from typing import Any

from anthropic import AsyncAnthropic

from src.core.config import get_settings
from src.core.logging import get_logger

settings = get_settings()
logger = get_logger("llm")

_client = AsyncAnthropic(api_key=settings.anthropic_api_key) if settings.anthropic_api_key else None


async def complete(
    system_prompt: str,
    user_message: str,
    max_tokens: int = 1024,
    model: str | None = None,
) -> str:
    """Return raw text completion."""
    if _client is None:
        raise RuntimeError("ANTHROPIC_API_KEY is not configured")

    response = await _client.messages.create(
        model=model or settings.default_llm_model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    return "".join(block.text for block in response.content if block.type == "text")


async def complete_structured(
    system_prompt: str,
    user_message: str,
    max_tokens: int = 1024,
    model: str | None = None,
) -> dict[str, Any]:
    """
    Ask the model to return JSON only, then parse it.

    The system prompt passed in MUST instruct the model to return raw JSON
    with no markdown fences or preamble (see prompts/ for examples).
    """
    raw = await complete(system_prompt, user_message, max_tokens=max_tokens, model=model)
    cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logger.error("llm.structured_parse_failed", raw=raw[:500])
        raise
