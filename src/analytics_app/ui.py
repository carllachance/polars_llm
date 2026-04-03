from __future__ import annotations

import panel as pn
import pandas as pd

from analytics_app.charts import build_bokeh_chart
from analytics_app.model_adapter import ModelConfig, build_model_client
from analytics_app.models.types import AppState, ResultBundle
from analytics_app.pipeline import InterpretationPipeline
from analytics_app.query_engine import QueryEngine

pn.extension("tabulator")

EXAMPLE_PROMPTS = [
    "Balance",
    "Net flow",
    "Top contributors",
    "8:30 open window",
    "Compare to prior days",
]


class AnalyticsApp:
    def __init__(self) -> None:
        self.state = AppState()
        self.pipeline = InterpretationPipeline(
            model_client=build_model_client(ModelConfig()),
            query_engine=QueryEngine(),
        )

        self.question_input = pn.widgets.TextAreaInput(
            placeholder="Ask a question about your data...",
            sizing_mode="stretch_width",
            height=88,
            max_length=1000,
        )
        self.run_button = pn.widgets.Button(name="Analyze", button_type="primary", width=120, height=56)
        self.run_button.on_click(self._run_question)

        self.interpretation_row = pn.Row(sizing_mode="stretch_width")
        self.results_area = pn.Column(sizing_mode="stretch_width")
        self.details_area = pn.Column(sizing_mode="stretch_width")
        self.history_area = pn.Column(sizing_mode="stretch_width")

        self.example_chip_row = pn.FlexBox(
            *[self._make_prompt_chip(text) for text in EXAMPLE_PROMPTS],
            flex_wrap="wrap",
            gap="10px",
            sizing_mode="stretch_width",
        )
        self._seed_example()

    def _make_prompt_chip(self, text: str) -> pn.widgets.Button:
        button = pn.widgets.Button(
            name=text,
            button_type="light",
            width=140,
            styles={
                "border": "1px solid #cbd5e1",
                "border-radius": "999px",
                "background": "#f8fbfd",
            },
        )

        def _handle(_: object) -> None:
            mapping = {
                "Balance": "What was our balance from 8:29 to 8:33 over the past 10 days?",
                "Net flow": "What was our net flow during the first five minutes of the day?",
                "Top contributors": "Who were the top contributors to movement this week?",
                "8:30 open window": "How did balances behave around the 8:30 open window?",
                "Compare to prior days": "Compare the latest day to prior days.",
            }
            self.question_input.value = mapping.get(text, text)

        button.on_click(_handle)
        return button

    def _seed_example(self) -> None:
        self.question_input.value = "What was our balance from 8:29 to 8:33 over the past 10 days?"
        self._run_pipeline(self.question_input.value)

    def _run_question(self, _: object) -> None:
        self._run_pipeline(self.question_input.value)

    def _run_pipeline(self, question: str) -> None:
        if not question.strip():
            return
        self.state.current_question = question
        self.state.history.append(question)
        result = self.pipeline.run(question)
        self.state.current_interpretation = result.interpretation
        self.state.current_results = result
        self.state.chart_specs = [card.chart_spec for card in result.cards]
        self._refresh_views(result)

    def _refresh_views(self, result: ResultBundle) -> None:
        i = result.interpretation
        self.interpretation_row[:] = [
            self._info_chip("Metric", i.metric.replace("_", " ").title()),
            self._info_chip("Time window", i.time_window),
            self._info_chip("Date range", i.date_range),
            self._info_chip("Table", i.table),
            self._info_chip("Chart type", i.chart_type),
        ]

        hero_cards = [card for card in result.cards if card.role == "hero"]
        other_cards = [card for card in result.cards if card.role != "hero"]
        hero_layout = [self._chart_card(card) for card in hero_cards]
        supporting_layout = [self._chart_card(card) for card in other_cards]
        responsive_grid = pn.FlexBox(*supporting_layout, flex_wrap="wrap", gap="16px", sizing_mode="stretch_width")
        self.results_area[:] = [*hero_layout, responsive_grid]

        self.details_area[:] = [self._details_panel(result)]
        self.history_area[:] = [self._history_panel()]

    def _info_chip(self, label: str, value: str) -> pn.pane.HTML:
        return pn.pane.HTML(
            f"""
            <div style="padding:10px 14px;border:1px solid #d7e0ea;border-radius:14px;background:#f8fbfd;min-width:150px;">
              <div style="font-size:11px;letter-spacing:0.04em;text-transform:uppercase;color:#5b6b7a;">{label}</div>
              <div style="font-size:15px;font-weight:600;color:#183046;">{value}</div>
            </div>
            """,
            sizing_mode="stretch_width",
        )

    def _chart_card(self, card) -> pn.Column:
        chart = build_bokeh_chart(card.chart_spec)
        width_policy = "max" if card.role == "hero" else "fit"
        return pn.Column(
            pn.pane.HTML(
                f"""
                <div style="padding-bottom:8px;">
                  <div style="font-size:22px;font-weight:650;color:#183046;">{card.title}</div>
                  <div style="font-size:14px;color:#526171;margin-top:6px;">{card.analysis}</div>
                  <div style="font-size:13px;color:#6b7a88;margin-top:6px;">Why this chart: {card.why_this_chart or "N/A"}</div>
                </div>
                """
            ),
            pn.pane.Bokeh(chart, sizing_mode="stretch_width"),
            styles={
                "background": "#ffffff",
                "border": "1px solid #dde6ef",
                "border-radius": "18px",
                "padding": "18px",
                "box-shadow": "0 10px 30px rgba(15, 23, 42, 0.06)",
            },
            sizing_mode="stretch_width",
            min_width=320,
            max_width=None if width_policy == "max" else 520,
        )

    def _details_panel(self, result: ResultBundle) -> pn.Column:
        sample_df = pd.DataFrame(result.sample_rows)
        sample = pn.widgets.Tabulator(sample_df, disabled=True, pagination=None, sizing_mode="stretch_width")
        html = f"""
        <div style="padding:6px 0 14px 0;">
          <div style="font-size:18px;font-weight:650;color:#183046;">Details & Inspection</div>
          <div style="color:#5b6b7a;margin-top:6px;">Query plan / summary</div>
          <div style="font-size:14px;color:#183046;">{result.query_plan}</div>
          <div style="color:#5b6b7a;margin-top:12px;">Tables used</div>
          <div>{", ".join(result.tables_used)}</div>
          <div style="color:#5b6b7a;margin-top:12px;">Field definitions</div>
          <div>{", ".join(result.field_definitions)}</div>
          <div style="color:#5b6b7a;margin-top:12px;">Assumptions</div>
          <div>{"; ".join(result.assumptions)}</div>
          <div style="color:#5b6b7a;margin-top:12px;">Warnings</div>
          <div>{"; ".join(result.warnings) if result.warnings else "None"}</div>
          <div style="color:#5b6b7a;margin-top:12px;">Export</div>
          <div>{result.export_note}</div>
        </div>
        """
        return pn.Column(
            pn.pane.HTML(html, sizing_mode="stretch_width"),
            pn.pane.Markdown("**Sample rows**"),
            sample,
            styles={
                "background": "#ffffff",
                "border": "1px solid #dde6ef",
                "border-radius": "18px",
                "padding": "18px",
            },
            sizing_mode="stretch_width",
        )

    def _history_panel(self) -> pn.Column:
        recent = "<br>".join(self.state.history[-5:][::-1]) or "No history yet."
        return pn.Column(
            pn.pane.HTML(
                f"""
                <div style="padding:6px 0;">
                  <div style="font-size:18px;font-weight:650;color:#183046;">Follow-up history</div>
                  <div style="font-size:14px;color:#526171;margin-top:8px;">{recent}</div>
                </div>
                """
            ),
            styles={
                "background": "#ffffff",
                "border": "1px solid #dde6ef",
                "border-radius": "18px",
                "padding": "18px",
            },
            sizing_mode="stretch_width",
        )

    def view(self):
        header = pn.pane.HTML(
            """
            <div style="padding:8px 0 4px 0;">
              <div style="font-size:34px;font-weight:700;color:#183046;">Quiet Analytics</div>
              <div style="font-size:15px;color:#526171;margin-top:8px;max-width:780px;">
                Plain-English question to visible interpretation, charts, short analysis, and inspection-ready detail.
              </div>
            </div>
            """
        )
        question_bar = pn.Row(self.question_input, self.run_button, sizing_mode="stretch_width")
        sidebar = pn.Column(self.details_area, self.history_area, width=420)
        main = pn.Column(
            header,
            question_bar,
            self.example_chip_row,
            self.interpretation_row,
            self.results_area,
            sizing_mode="stretch_width",
        )
        return pn.template.FastListTemplate(
            title="Quiet Analytics",
            main=[main],
            sidebar=[sidebar],
            accent_base_color="#0f766e",
            header_background="#183046",
            main_layout=None,
            theme_toggle=False,
        )


def create_app():
    return AnalyticsApp().view()
