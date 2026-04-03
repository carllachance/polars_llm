from __future__ import annotations

import polars as pl

from analytics_app.demo_data import make_demo_intraday_frame
from analytics_app.models.types import Interpretation


class QueryEngine:
    """First-pass query seam for demo mode and future Polars/parquet execution."""

    def __init__(self) -> None:
        self._demo_frame = make_demo_intraday_frame()

    def run(self, interpretation: Interpretation) -> pl.DataFrame:
        frame = self._demo_frame
        if interpretation.metric == "balance":
            return frame.select(
                ["event_date", "event_ts", "minute_label", "balance", "net_amt", "counterparty"]
            )
        return frame.select(
            ["event_date", "event_ts", "minute_label", "net_amt", "counterparty"]
        )
