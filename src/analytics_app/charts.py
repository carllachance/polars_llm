from __future__ import annotations

from bokeh.models import ColumnDataSource, HoverTool
from bokeh.palettes import Blues6
from bokeh.plotting import figure

from analytics_app.models.types import ChartSpec


def build_bokeh_chart(spec: ChartSpec):
    if spec.chart_type == "line_basic":
        source = ColumnDataSource(spec.data)
        fig = figure(
            x_axis_type="datetime",
            height=330,
            sizing_mode="stretch_width",
            toolbar_location=None,
            background_fill_color="#fbfcfd",
            border_fill_color="#fbfcfd",
        )
        fig.line(spec.x, spec.y, source=source, line_width=3, color="#0f766e", alpha=0.9)
        fig.scatter(spec.x, spec.y, source=source, size=6, color="#134e4a", alpha=0.7)
        fig.add_tools(HoverTool(tooltips=[("Time", "@minute_label"), ("Value", f"@{spec.y}")]))
        fig.title.text = spec.title
        fig.xgrid.grid_line_color = "#e2e8f0"
        fig.ygrid.grid_line_color = "#e2e8f0"
        return fig

    if spec.chart_type == "topn_bar":
        source = ColumnDataSource(spec.data)
        categories = list(spec.data[spec.x])
        fig = figure(
            x_range=categories,
            height=280,
            sizing_mode="stretch_width",
            toolbar_location=None,
            background_fill_color="#fbfcfd",
            border_fill_color="#fbfcfd",
        )
        fig.vbar(x=spec.x, top=spec.y, width=0.6, source=source, color=Blues6[3])
        fig.add_tools(HoverTool(tooltips=[("Category", f"@{spec.x}"), ("Value", f"@{spec.y}{{0.00}}")]))
        fig.title.text = spec.title
        fig.xgrid.grid_line_color = None
        fig.ygrid.grid_line_color = "#e2e8f0"
        fig.xaxis.major_label_orientation = 0.8
        return fig

    raise ValueError(f"Unsupported chart type: {spec.chart_type}")
