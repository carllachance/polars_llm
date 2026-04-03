from __future__ import annotations

from analytics_app.models.types import (
    ChartTemplate,
    ConceptDefinition,
    FieldDefinition,
    TableDefinition,
)


FIELDS: dict[str, FieldDefinition] = {
    "opnb": FieldDefinition(
        key="opnb",
        label="Opening Balance",
        description="Opening balance observed at the start of the interval.",
        units="USD",
        role="balance_component",
        warnings=["Opening balance may be stale for partially loaded intraday windows."],
        aggregation_rules=["Use last non-null in time order for point-in-time views."],
    ),
    "net_amt": FieldDefinition(
        key="net_amt",
        label="Transaction Amount",
        description="Signed transaction amount for each event.",
        units="USD",
        role="flow",
        aggregation_rules=["Sum across rows for period net flow."],
    ),
    "event_ts": FieldDefinition(
        key="event_ts",
        label="Event Timestamp",
        description="Timestamp of the recorded event.",
        role="time",
        aggregation_rules=["Bucket to minute or second depending on requested granularity."],
    ),
    "counterparty": FieldDefinition(
        key="counterparty",
        label="Counterparty",
        description="Primary counterparty associated with the event.",
        role="dimension",
        aggregation_rules=["Group by for comparisons and contribution analysis."],
    ),
}


CONCEPTS: dict[str, ConceptDefinition] = {
    "balance": ConceptDefinition(
        key="balance",
        label="Balance",
        description="Derived point-in-time balance combining opening balance and net movement.",
        source_fields=["opnb", "net_amt", "event_ts"],
        synonyms=["balance", "book", "position"],
        derived=True,
        notes=["Typically rendered as a time series for short intraday windows."],
    ),
    "opening_balance": ConceptDefinition(
        key="opening_balance",
        label="Opening Balance",
        description="Opening balance at the start of a window or day.",
        source_fields=["opnb"],
        synonyms=["opening balance", "open balance"],
    ),
    "transaction_amount": ConceptDefinition(
        key="transaction_amount",
        label="Transaction Amount",
        description="Signed transaction amount over a period.",
        source_fields=["net_amt"],
        synonyms=["transaction amount", "net amount", "flow"],
    ),
}


TABLES: dict[str, TableDefinition] = {
    "cash_activity_intraday": TableDefinition(
        key="cash_activity_intraday",
        path="data/demo_cash_activity.parquet",
        grain="event-level intraday cash activity",
        time_column="event_ts",
        date_column="event_date",
        dimensions=["counterparty", "desk", "currency"],
        metrics=["opnb", "net_amt", "balance"],
        safe_aggregations=["sum(net_amt)", "last(balance)", "last(opnb)"],
        notes=[
            "Demo table for the prototype; real parquet execution can be wired here later.",
            "Best fit for intraday windows such as the 8:29 to 8:33 sample question.",
        ],
    )
}


CHARTS: dict[str, ChartTemplate] = {
    "line_basic": ChartTemplate(
        key="line_basic",
        label="Basic Line",
        question_fit="How did a metric move over time?",
        required_columns=["x", "y"],
        optional_columns=["tooltip", "band"],
        when_to_use="Single metric trends with continuous time.",
        when_not_to_use="Categorical comparisons with many peer series.",
        layout_solo="hero",
        layout_grid="standard",
    ),
    "multi_line": ChartTemplate(
        key="multi_line",
        label="Multi-line",
        question_fit="How do peer groups compare over time?",
        required_columns=["x", "y", "series"],
        optional_columns=["tooltip"],
        when_to_use="Side-by-side comparison of a small number of categories.",
        when_not_to_use="High-cardinality dimensions that would create spaghetti charts.",
        layout_solo="hero",
        layout_grid="standard",
    ),
    "topn_bar": ChartTemplate(
        key="topn_bar",
        label="Top-N Bar",
        question_fit="Who contributed the most?",
        required_columns=["category", "value"],
        optional_columns=["delta"],
        when_to_use="Ranked contribution or top/bottom lists.",
        when_not_to_use="Dense time series analysis.",
        layout_solo="standard",
        layout_grid="supporting",
    ),
    "heatmap": ChartTemplate(
        key="heatmap",
        label="Heatmap",
        question_fit="Where are concentrations over time buckets or dimensions?",
        required_columns=["x", "y", "value"],
        optional_columns=["tooltip"],
        when_to_use="Patterns across a time grid or matrix-like relationship.",
        when_not_to_use="Precise trend reading where line charts are clearer.",
        layout_solo="standard",
        layout_grid="supporting",
    ),
    "scatter": ChartTemplate(
        key="scatter",
        label="Scatter",
        question_fit="Are two measures related, and which points stand out?",
        required_columns=["x", "y"],
        optional_columns=["size", "color"],
        when_to_use="Outlier or relationship analysis.",
        when_not_to_use="Ordered trend questions.",
        layout_solo="standard",
        layout_grid="supporting",
    ),
    "kpi_cards": ChartTemplate(
        key="kpi_cards",
        label="KPI Cards",
        question_fit="What are the key headline numbers?",
        required_columns=["label", "value"],
        optional_columns=["delta"],
        when_to_use="Quick summary above or beside charts.",
        when_not_to_use="When the user needs shape, not just magnitude.",
        layout_solo="standard",
        layout_grid="compact",
    ),
    "small_multiples": ChartTemplate(
        key="small_multiples",
        label="Small Multiples",
        question_fit="How do many comparable series behave in parallel?",
        required_columns=["series", "x", "y"],
        optional_columns=["highlight"],
        when_to_use="Many categories with consistent scales.",
        when_not_to_use="Single hero story or very limited screen space.",
        layout_solo="standard",
        layout_grid="supporting",
    ),
}
