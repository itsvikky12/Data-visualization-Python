"""Unit 2: show a time series and animate business performance by month."""

from pathlib import Path

import plotly.express as px

from business_data import make_sales_data


def main() -> None:
    data = make_sales_data(days=365)
    data["month"] = data["date"].dt.to_period("M").astype(str)
    monthly = (
        data.groupby(["month", "region"], as_index=False)
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), units=("units", "sum"))
        .sort_values(["month", "region"])
    )

    trend = px.line(
        monthly,
        x="month",
        y="revenue",
        color="region",
        markers=True,
        title="Monthly revenue by region",
        labels={"month": "Month", "revenue": "Revenue ($)", "region": "Region"},
        template="plotly_white",
    )
    trend.update_layout(yaxis_tickprefix="$", yaxis_tickformat=",")

    # Keep the axis ranges fixed so the points do not jump as months change.
    animation = px.scatter(
        monthly,
        x="revenue",
        y="profit",
        color="region",
        size="units",
        animation_frame="month",
        animation_group="region",
        hover_name="region",
        range_x=[0, monthly["revenue"].max() * 1.12],
        range_y=[0, monthly["profit"].max() * 1.12],
        title="Revenue and profit through the year",
        labels={"revenue": "Monthly revenue ($)", "profit": "Monthly profit ($)"},
        template="plotly_white",
    )

    output_dir = Path(__file__).parent / "outputs"
    output_dir.mkdir(exist_ok=True)
    trend.write_html(output_dir / "unit2_monthly_trend.html", include_plotlyjs="cdn")
    animation.write_html(output_dir / "unit2_monthly_animation.html", include_plotlyjs="cdn")

    best_month = monthly.groupby("month")["revenue"].sum().idxmax()
    best_region = monthly.groupby("region")["revenue"].sum().idxmax()
    print(f"Saved Unit 2 charts in {output_dir}")
    print(f"Story to investigate: {best_month} had the highest revenue; {best_region} led overall.")


if __name__ == "__main__":
    main()
