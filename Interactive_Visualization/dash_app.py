"""Unit 3: a small Dash app with filters, callbacks, and click interaction."""

import plotly.express as px
import pandas as pd
from dash import Dash, Input, Output, dcc, html

from business_data import make_sales_data


import utils.transport
import utils.session
sales = make_sales_data()
app = Dash(__name__)

app.layout = html.Main(
    [
        html.H1("Sales Explorer"),
        html.P("Choose filters, zoom the chart, then click a point for its details."),
        html.Div(
            [
                html.Label("Region"),
                dcc.Dropdown(
                    id="region-filter",
                    options=[{"label": "All regions", "value": "All"}]
                    + [{"label": value, "value": value} for value in sorted(sales.region.unique())],
                    value="All",
                    clearable=False,
                ),
                html.Label("Category"),
                dcc.Dropdown(
                    id="category-filter",
                    options=[{"label": "All categories", "value": "All"}]
                    + [{"label": value, "value": value} for value in sorted(sales.category.unique())],
                    value="All",
                    clearable=False,
                ),
            ],
            style={"maxWidth": "420px", "display": "grid", "gap": "8px"},
        ),
        html.H2(id="summary"),
        dcc.Graph(id="revenue-chart", config={"scrollZoom": True}),
        html.P("Click details: ", id="selected-point"),
    ],
    style={"fontFamily": "Arial, sans-serif", "maxWidth": "1100px", "margin": "32px auto"},
)


@app.callback(
    Output("revenue-chart", "figure"),
    Output("summary", "children"),
    Input("region-filter", "value"),
    Input("category-filter", "value"),
)
def update_dashboard(region: str, category: str):
    filtered = sales.copy()
    if region != "All":
        filtered = filtered[filtered["region"] == region]
    if category != "All":
        filtered = filtered[filtered["category"] == category]

    daily = filtered.groupby("date", as_index=False)["revenue"].sum()
    figure = px.line(
        daily,
        x="date",
        y="revenue",
        markers=True,
        title="Revenue over time",
        labels={"date": "Date", "revenue": "Revenue ($)"},
        template="plotly_white",
    )
    figure.update_layout(yaxis_tickprefix="$", yaxis_tickformat=",")
    total = filtered["revenue"].sum()
    summary = f"{len(filtered):,} rows · ${total:,.0f} revenue"
    return figure, summary


@app.callback(
    Output("selected-point", "children"),
    Input("revenue-chart", "clickData"),
)
def show_clicked_point(click_data):
    if not click_data or not click_data.get("points"):
        return "Click a point to see the date and revenue."
    point = click_data["points"][0]
    clicked_date = pd.to_datetime(point["x"]).strftime("%b %d, %Y")
    return f"Clicked {clicked_date}: ${point['y']:,.0f} revenue"


if __name__ == "__main__":
    app.run(debug=True)
