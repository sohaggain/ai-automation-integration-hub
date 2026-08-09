"""Base class all pipeline agents (Research, Sales, CRM, Email, Reporting, etc.) inherit from."""
from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Any

from src.core.logging import get_logger

logger = get_logger("agent")


@dataclass
class AgentContext:
    """Shared state passed between agents in a pipeline (mirrors a LangGraph state object)."""

    run_id: str
    input_data: dict[str, Any]
    results: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    requires_human_approval: bool = False


class BaseAgent(abc.ABC):
    name: str = "base_agent"

    @abc.abstractmethod
    async def run(self, context: AgentContext) -> AgentContext:
        """Execute this agent's step and return the updated context."""
        raise NotImplementedError

    async def safe_run(self, context: AgentContext) -> AgentContext:
        """Wraps `run` with logging + error isolation so one agent failure doesn't crash the pipeline."""
        logger.info("agent.start", agent=self.name, run_id=context.run_id)
        try:
            context = await self.run(context)
            logger.info("agent.success", agent=self.name, run_id=context.run_id)
        except Exception as exc:  # noqa: BLE001 — intentional: isolate agent failures
            logger.error("agent.failed", agent=self.name, run_id=context.run_id, error=str(exc))
            context.errors.append(f"{self.name}: {exc}")
        return context
