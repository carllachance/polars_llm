from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class FieldDefinition:
    key: str
    label: str
    description: str
    units: str | None = None
    role: str | None = None
    warnings: list[str] = field(default_factory=list)
    aggregation_rules: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ConceptDefinition:
    key: str
    label: str
    description: str
    source_fields: list[str]
    synonyms: list[str] = field(default_factory=list)
    derived: bool = False
    notes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class TableDefinition:
    key: str
    path: str
    grain: str
    time_column: str
    date_column: str
    dimensions: list[str]
    metrics: list[str]
    safe_aggregations: list[str]
    notes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ChartTemplate:
    key: str
    label: str
    question_fit: str
    required_columns: list[str]
    optional_columns: list[str]
    when_to_use: str
    when_not_to_use: str
    layout_solo: str
    layout_grid: str


@dataclass(slots=True)
class Interpretation:
    raw_question: str
    metric: str
    time_window: str
    date_range: str
    table: str
    chart_type: str
    grain: str
    assumptions: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    resolved_dimensions: list[str] = field(default_factory=list)
    follow_up_hints: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ChartSpec:
    key: str
    role: str
    title: str
    chart_type: str
    data: Any
    x: str | None = None
    y: str | None = None
    color: str | None = None
    detail: str | None = None


@dataclass(slots=True)
class ResultCard:
    key: str
    title: str
    role: str
    chart_spec: ChartSpec
    analysis: str
    why_this_chart: str | None = None


@dataclass(slots=True)
class ResultBundle:
    interpretation: Interpretation
    cards: list[ResultCard]
    query_plan: str
    tables_used: list[str]
    field_definitions: list[str]
    assumptions: list[str]
    warnings: list[str]
    sample_rows: list[dict[str, Any]]
    export_note: str


@dataclass(slots=True)
class AppState:
    current_question: str = ""
    current_interpretation: Interpretation | None = None
    current_results: ResultBundle | None = None
    chart_specs: list[ChartSpec] = field(default_factory=list)
    history: list[str] = field(default_factory=list)
