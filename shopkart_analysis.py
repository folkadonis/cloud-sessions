"""Plot monthly counts of delivered orders from a Shopkart CSV."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_monthly_delivered_orders(
    csv_path: Path, output_path: Path
) -> pd.Series:
    """Read orders, keep delivered rows, plot monthly counts, and save the chart."""
    orders = pd.read_csv(csv_path, parse_dates=["order_date"])
    required_columns = {"order_status", "order_date"}
    missing_columns = required_columns.difference(orders.columns)
    if missing_columns:
        raise ValueError(
            "CSV is missing required columns: " + ", ".join(sorted(missing_columns))
        )

    delivered = orders.loc[orders["order_status"].eq("Delivered")]
    monthly_counts = delivered.groupby(
        delivered["order_date"].dt.to_period("M")
    ).size()

    ax = monthly_counts.plot(kind="bar", color="#3b82f6", width=0.8)
    ax.set_title("Delivered Orders per Month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Order Count")
    ax.tick_params(axis="x", labelrotation=45)
    ax.figure.tight_layout()
    ax.figure.savefig(output_path, dpi=150)
    plt.close(ax.figure)

    return monthly_counts


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Plot monthly delivered order counts from a CSV."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("shopkart_data/orders.csv"),
        help="Path to orders CSV (default: shopkart_data/orders.csv)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("monthly_delivered_orders.png"),
        help="Path for the bar chart (default: monthly_delivered_orders.png)",
    )
    args = parser.parse_args()
    counts = plot_monthly_delivered_orders(args.input, args.output)
    print(counts.to_string())
    print("Chart saved to " + str(args.output))


if __name__ == "__main__":
    main()
