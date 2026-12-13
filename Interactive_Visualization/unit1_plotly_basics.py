"""Unit 1: build interactive scatter, bar, and line charts with Plotly."""

from pathlib import Path

import plotly.express as px

from business_data import make_sales_data


def main() -> None:
    data = make_sales_data()
    output_dir = Path(__file__).parent / "outputs"
    output_dir.mkdir(exist_ok=True)

    # Scatter: compare revenue and profit for each region/category/product.
    scatter = px.scatter(
        data,
        x="revenue",
        y="profit",
        color="category",
        size="units",
        hover_name="product",
        custom_data=["region", "date"],
        title="Do higher-revenue sales also produce more profit?",
        labels={"revenue": "Revenue ($)", "profit": "Profit ($)"},
        template="plotly_white",
    )
    scatter.update_traces(
        hovertemplate=(
            "<b>%{hovertext}</b><br>Revenue: $%{x:,.0f}<br>"
            "Profit: $%{y:,.0f}<br>Region: %{customdata[0]}<br>"
            "Date: %{customdata[1]|%b %d, %Y}<extra></extra>"
        )
    )

    # Bar: compare totals, then use Plotly's toolbar to zoom or select marks.
    by_region = data.groupby("region", as_index=False)["revenue"].sum()
    bar = px.bar(
        by_region,
        x="region",
        y="revenue",
        color="region",
        title="Revenue by region",
        labels={"region": "Region", "revenue": "Revenue ($)"},
        template="plotly_white",
    )
    bar.update_layout(showlegend=False, yaxis_tickprefix="$", yaxis_tickformat=",")

    # Line: dates are continuous, so aggregate daily revenue before plotting.
    daily = data.groupby("date", as_index=False)["revenue"].sum()
    line = px.line(
        daily,
        x="date",
        y="revenue",
        markers=True,
        title="Daily revenue over time",
        labels={"date": "Date", "revenue": "Revenue ($)"},
        template="plotly_white",
    )
    line.update_layout(yaxis_tickprefix="$", yaxis_tickformat=",")

    for name, figure in (("scatter", scatter), ("bar", bar), ("line", line)):
        path = output_dir / f"unit1_{name}.html"
        figure.write_html(path, include_plotlyjs="cdn")
        print(f"Saved {path}")


if __name__ == "__main__":
    main()
