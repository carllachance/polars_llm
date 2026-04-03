from __future__ import annotations

from analytics_app.model_adapter import BaseModelClient
from analytics_app.models.types import ChartSpec, ResultBundle, ResultCard
from analytics_app.query_engine import QueryEngine
from analytics_app.registry import CONCEPTS, FIELDS, TABLES


class InterpretationPipeline:
    def __init__(self, model_client: BaseModelClient, query_engine: QueryEngine) -> None:
        self.model_client = model_client
        self.query_engine = query_engine

    def run(self, question: str) -> ResultBundle:
        interpretation = self.model_client.interpret_question(question)
        frame = self.query_engine.run(interpretation)
        pandas_df = frame.to_pandas()

        hero_spec = ChartSpec(
            key="balance_hero",
            role="hero",
            title="Balance across the 8:29-8:33 window",
            chart_type="line_basic",
            data=pandas_df,
            x="event_ts",
            y="balance" if "balance" in pandas_df.columns else "net_amt",
            detail="Shows the requested metric over the intraday window for each business day.",
        )
        supporting_spec = ChartSpec(
            key="counterparty_support",
            role="supporting",
            title="Average net flow by counterparty",
            chart_type="topn_bar",
            data=(
                pandas_df.groupby("counterparty", as_index=False)["net_amt"]
                .mean()
                .sort_values("net_amt", ascending=False)
            ),
            x="counterparty",
            y="net_amt",
            detail="Helps explain which counterparties contributed most to movement in the window.",
        )

        cards = [
            ResultCard(
                key="hero",
                title=hero_spec.title,
                role="hero",
                chart_spec=hero_spec,
                analysis=(
                    "Balance trends gently upward across the last 10 business days, with a slightly wider spread"
                    " near 8:31-8:32."
                ),
                why_this_chart="A single full-width line chart is the clearest first read for a short time-window trend.",
            ),
            ResultCard(
                key="supporting",
                title=supporting_spec.title,
                role="supporting",
                chart_spec=supporting_spec,
                analysis="Northwind leads average net flow in this mocked sample, with Blue River close behind.",
                why_this_chart="A ranked bar chart gives fast context for contribution analysis without shrinking the hero view.",
            ),
        ]

        concept = CONCEPTS[interpretation.metric]
        table = TABLES[interpretation.table]
        field_defs = [FIELDS[field].label for field in concept.source_fields if field in FIELDS]

        return ResultBundle(
            interpretation=interpretation,
            cards=cards,
            query_plan=(
                f"Resolve '{interpretation.metric}' as concept -> select {table.key} -> filter to "
                f"{interpretation.date_range} and {interpretation.time_window} -> aggregate at {interpretation.grain}."
            ),
            tables_used=[table.key],
            field_definitions=field_defs,
            assumptions=interpretation.assumptions,
            warnings=interpretation.warnings or table.notes[:1],
            sample_rows=frame.head(5).to_dicts(),
            export_note="Export placeholder: CSV/PNG/shareable view can be attached here later.",
        )
