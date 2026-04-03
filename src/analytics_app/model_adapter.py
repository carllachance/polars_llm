from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from analytics_app.models.types import Interpretation


@dataclass(slots=True)
class ModelConfig:
    provider: str = "mock"
    model_name: str = "demo-interpreter"
    mode: str = "local-dev"


class BaseModelClient(ABC):
    """Provider-neutral interface for question interpretation and future analysis calls."""

    def __init__(self, config: ModelConfig) -> None:
        self.config = config

    @abstractmethod
    def interpret_question(self, question: str) -> Interpretation:
        raise NotImplementedError


class MockModelClient(BaseModelClient):
    """Deterministic mock model for local UI development."""

    def interpret_question(self, question: str) -> Interpretation:
        lower = question.lower()
        metric = "balance" if "balance" in lower else "transaction_amount"
        date_range = "last 10 business days" if "10 day" in lower else "last 5 business days"
        time_window = "8:29-8:33" if "8:29" in lower or "8:33" in lower else "market open"
        return Interpretation(
            raw_question=question,
            metric=metric,
            time_window=time_window,
            date_range=date_range,
            table="cash_activity_intraday",
            chart_type="line_basic",
            grain="1 minute",
            assumptions=[
                "Business-day calendar uses weekdays in demo mode.",
                "Balance is approximated from opening balance plus cumulative net amount.",
            ],
            warnings=[],
            resolved_dimensions=["event_ts"],
            follow_up_hints=[
                "Show only the last 5 days",
                "Use 15-second buckets",
                "Compare by counterparty",
            ],
        )


class EnterpriseModelAdapter(BaseModelClient):
    """Future integration point for a work or enterprise model."""

    def interpret_question(self, question: str) -> Interpretation:
        raise NotImplementedError(
            "Plug your enterprise/work model here. Keep prompt assembly and provider SDK calls inside this adapter."
        )


def build_model_client(config: ModelConfig) -> BaseModelClient:
    if config.provider == "mock":
        return MockModelClient(config)
    if config.provider == "enterprise":
        return EnterpriseModelAdapter(config)
    raise ValueError(f"Unknown model provider: {config.provider}")
