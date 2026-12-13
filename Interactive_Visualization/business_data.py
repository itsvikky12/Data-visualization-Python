"""Small, repeatable sales dataset shared by the four lesson units."""

from __future__ import annotations

import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "date",
    "region",
    "category",
    "product",
    "units",
    "revenue",
    "profit",
}


def make_sales_data(days: int = 180, seed: int = 42) -> pd.DataFrame:
    """Create deterministic fictional daily sales by region and category."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range(
        end=pd.Timestamp.now().normalize(), periods=days, freq="D"
    )
    regions = {"North": 1.12, "South": 0.94, "East": 1.04, "West": 1.20}
    products = {
        "Electronics": ("Headphones", "Tablet", "Laptop"),
        "Home": ("Lamp", "Coffee maker", "Desk chair"),
        "Clothing": ("T-shirt", "Jacket", "Sneakers"),
    }
    average_price = {"Electronics": 260, "Home": 95, "Clothing": 65}
    profit_margin = {"Electronics": 0.22, "Home": 0.31, "Clothing": 0.38}
    rows = []

    for day_number, date in enumerate(dates):
        month_effect = 1 + 0.16 * np.sin(2 * np.pi * day_number / 30.4)
        weekday_effect = 1.12 if date.dayofweek in (4, 5) else 1.0
        for region, region_effect in regions.items():
            for category, category_products in products.items():
                units = int(rng.integers(5, 24))
                revenue = round(
                    units
                    * average_price[category]
                    * region_effect
                    * month_effect
                    * weekday_effect
                    * rng.uniform(0.88, 1.12),
                    2,
                )
                margin = profit_margin[category] + rng.normal(0, 0.018)
                rows.append(
                    {
                        "date": date,
                        "region": region,
                        "category": category,
                        "product": rng.choice(category_products),
                        "units": units,
                        "revenue": revenue,
                        "profit": round(revenue * margin, 2),
                    }
                )

    return pd.DataFrame(rows)


def validate_sales_data(frame: pd.DataFrame) -> pd.DataFrame:
    """Check and normalize an uploaded/API sales table."""
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"The sales data is missing these columns: {names}")

    clean = frame.copy()
    clean["date"] = pd.to_datetime(clean["date"], errors="coerce")
    for column in ("units", "revenue", "profit"):
        clean[column] = pd.to_numeric(clean[column], errors="coerce")
    clean = clean.dropna(subset=["date", "units", "revenue", "profit"])
    if clean.empty:
        raise ValueError("The sales data has no valid rows after date/number cleanup.")
    return clean
