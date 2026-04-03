# Quiet Analytics Prototype

First-pass local analytics app for parquet + Polars + Bokeh, built with Panel. It provides a calm analysis flow:

`plain-English question -> visible interpretation -> chart(s) + short analysis -> inspect/refine`

The current version is mocked but structured for clean extension into real parquet execution and a real LLM or enterprise model.

## Run

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
```

2. Start the app:

```powershell
panel serve src/analytics_app/main.py --show --autoreload
```

## What is included

- Large top question bar with example prompt chips
- Interpretation strip with visible metric / time window / date range / table / chart type
- Responsive chart canvas with hero and supporting chart roles
- Chart cards with title, Bokeh chart, short analysis, and why-this-chart text
- Details panel for query plan, tables used, field definitions, assumptions, warnings, sample rows, and export placeholder
- Session state for current question, interpretation, chart specs, results, and follow-up history

## Architecture notes

### Real Polars/parquet execution

- Query seam: [src/analytics_app/query_engine.py](C:\Users\carll\polars_llm\src\analytics_app\query_engine.py)
- Replace the demo dataframe with parquet scanning and real Polars query plans.
- Keep interpretation output stable so the UI and charting layers do not need provider-specific logic.

### Real LLM / model execution

- Model seam: [src/analytics_app/model_adapter.py](C:\Users\carll\polars_llm\src\analytics_app\model_adapter.py)
- `BaseModelClient` isolates interpretation from UI code.
- `MockModelClient` supports local/dev mode.
- `EnterpriseModelAdapter` is the marked future integration point for a work model.
- Model selection is config-driven through `ModelConfig` and `build_model_client`.

### Chart selection

- Registry: [src/analytics_app/registry.py](C:\Users\carll\polars_llm\src\analytics_app\registry.py)
- The app uses predefined chart templates rather than arbitrary generated chart code.
- First-pass chart selection lives in [src/analytics_app/pipeline.py](C:\Users\carll\polars_llm\src\analytics_app\pipeline.py), where question interpretation drives which result cards and chart specs are emitted.

### Layout selection

- UI composition: [src/analytics_app/ui.py](C:\Users\carll\polars_llm\src\analytics_app\ui.py)
- Hero cards render full-width.
- Supporting cards render in a wrapping responsive layout so multi-chart outputs stay readable instead of shrinking too aggressively.

## Sample query path

The seeded example question is:

`What was our balance from 8:29 to 8:33 over the past 10 days?`

It currently resolves to:

- Metric: `balance`
- Time window: `8:29-8:33`
- Date range: `last 10 business days`
- Table: `cash_activity_intraday`
- Charts: hero `line_basic` plus supporting `topn_bar`

## File structure

```text
src/analytics_app/
  charts.py
  demo_data.py
  main.py
  model_adapter.py
  pipeline.py
  query_engine.py
  registry.py
  ui.py
  models/
    types.py
```
