from __future__ import annotations

from datetime import datetime, time, timedelta

import numpy as np
import pandas as pd
import polars as pl


def make_demo_intraday_frame(days: int = 10) -> pl.DataFrame:
    now = datetime.now()
    business_days = pd.bdate_range(end=now.date(), periods=days)
    rows: list[dict[str, object]] = []
    rng = np.random.default_rng(7)

    for day_index, day in enumerate(business_days):
        base_open = 9_800 + (day_index * 22)
        balance = base_open
        for minute in range(0, 5):
            current_ts = datetime.combine(day.date(), time(8, 29)) + timedelta(minutes=minute)
            net_amt = float(rng.normal(loc=7.5, scale=16.0))
            balance = balance + net_amt
            rows.append(
                {
                    "event_date": day.date().isoformat(),
                    "event_ts": current_ts,
                    "minute_label": current_ts.strftime("%H:%M"),
                    "opnb": round(base_open, 2),
                    "net_amt": round(net_amt, 2),
                    "balance": round(balance + rng.normal(0, 3.5), 2),
                    "counterparty": ["Northwind", "Aperture", "Blue River"][minute % 3],
                    "desk": "Treasury",
                    "currency": "USD",
                }
            )
    return pl.DataFrame(rows)
