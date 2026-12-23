"""Load the synthetic Shopkart tables with Spark and render local charts."""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def java_major_version(java: Path) -> int | None:
    """Return a Java executable's major version, or None if it cannot be read."""
    result = subprocess.run(
        [str(java), "-version"],
        capture_output=True,
        text=True,
        check=False,
    )
    match = re.search(r'version "([^"]+)"', result.stderr + result.stdout)
    if result.returncode or not match:
        return None
    version = match.group(1)
    parts = version.split(".")
    return int(parts[1] if parts[0] == "1" else parts[0])


def configure_java() -> Path:
    """Prefer an installed Java 17+ runtime even if the shell selects Java 8."""
    candidates = []
    configured_home = os.environ.get("JAVA_HOME")
    if configured_home:
        candidates.append(Path(configured_home))

    program_files = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
    candidates.extend(
        sorted(
            (program_files / "Eclipse Adoptium").glob("jdk-*"),
            reverse=True,
        )
    )
    candidates.extend(
        sorted((program_files / "Java").glob("jdk-*"), reverse=True)
    )

    java_name = "java.exe" if os.name == "nt" else "java"
    seen = set()
    for candidate in candidates:
        candidate = candidate.resolve()
        if candidate in seen:
            continue
        seen.add(candidate)
        java = candidate / "bin" / java_name
        if not java.is_file():
            continue
        major = java_major_version(java)
        if major and major >= 17:
            os.environ["JAVA_HOME"] = str(candidate)
            os.environ["PATH"] = (
                str(java.parent) + os.pathsep + os.environ.get("PATH", "")
            )
            print("Using Java {} from {}".format(major, candidate))
            return candidate

    path_java = shutil.which("java")
    if path_java:
        java = Path(path_java).resolve()
        major = java_major_version(java)
        if major and major >= 17:
            candidate = java.parent.parent
            os.environ["JAVA_HOME"] = str(candidate)
            print("Using Java {} from {}".format(major, candidate))
            return candidate

    raise RuntimeError(
        "PySpark requires Java 17 or newer. Install a JDK 17+ or set JAVA_HOME "
        "to its installation before running this script."
    )


configure_java()
os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)

import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import (
    DateType,
    DecimalType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)


def main() -> None:
    """Load local Shopkart files, summarize them with Spark, and save a chart."""
    parser = argparse.ArgumentParser(
        description="Analyze the local synthetic Shopkart data with PySpark."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "order_analytics.png",
        help="Path for the generated chart.",
    )
    parser.add_argument(
        "--keep-ui",
        action="store_true",
        help="Keep the Spark UI running until Enter is pressed.",
    )
    args = parser.parse_args()
    data_dir = Path(__file__).resolve().parent

    orders_schema = StructType(
        [
            StructField("order_id", IntegerType()),
            StructField("customer_id", IntegerType()),
            StructField("order_date", DateType()),
            StructField("status", StringType()),
            StructField("channel", StringType()),
        ]
    )

    spark = (
        SparkSession.builder.appName("shopkart-local-analysis")
        .master("local[*]")
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")

    try:
        orders = spark.read.csv(
            str(data_dir / "orders.csv"), header=True, schema=orders_schema
        ).cache()
        items = spark.read.csv(
            str(data_dir / "order_items.csv"), header=True, inferSchema=True
        )
        customers = spark.read.csv(
            str(data_dir / "customers.csv"), header=True, inferSchema=True
        )
        products = spark.read.csv(
            str(data_dir / "products.csv"), header=True, inferSchema=True
        )
        events = spark.read.json(str(data_dir / "events.jsonl"))
        small = spark.createDataFrame(
            [(1, "web"), (2, "app")], ["id", "channel"]
        )

        orders.createOrReplaceTempView("orders")
        items.createOrReplaceTempView("order_items")
        products.createOrReplaceTempView("products")

        print("Orders schema:")
        orders.printSchema()
        print("Sample orders:")
        orders.show(3, truncate=False)
        print(
            "Row counts — orders: {}, items: {}, customers: {}, products: {}, "
            "events: {}".format(
                orders.count(),
                items.count(),
                customers.count(),
                products.count(),
                events.count(),
            )
        )
        print("Small demo schema: " + small.schema.simpleString())

        order_amount = F.col("line_total").cast(DecimalType(14, 2))
        monthly = (
            orders.join(items, "order_id")
            .groupBy(F.date_format("order_date", "yyyy-MM").alias("month"))
            .agg(F.sum(order_amount).alias("order_total"))
            .orderBy("month")
        )
        status_counts = orders.groupBy("status").count().orderBy("status")
        category_totals = (
            items.join(products, "product_id")
            .groupBy("category")
            .agg(F.sum(order_amount).alias("order_total"))
            .orderBy(F.desc("order_total"))
        )

        print("Monthly order totals:")
        monthly.show(24, truncate=False)
        print("Order counts by status:")
        status_counts.show(truncate=False)
        print("Order totals by category:")
        category_totals.show(truncate=False)

        monthly_rows = monthly.collect()
        status_rows = status_counts.collect()
        category_rows = category_totals.collect()
        render_charts(monthly_rows, status_rows, category_rows, args.output)
        print("Chart saved to " + str(args.output.resolve()))
        if args.keep_ui and spark.sparkContext.uiWebUrl:
            print("Spark UI: " + spark.sparkContext.uiWebUrl)
            input("Press Enter to stop the Spark session...")
    finally:
        spark.stop()


def render_charts(monthly, statuses, categories, output_path: Path) -> None:
    """Render Spark aggregation results into one three-panel PNG chart."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure, axes = plt.subplots(3, 1, figsize=(12, 13))
    figure.suptitle("Shopkart order analytics (synthetic data)", fontsize=17)

    months = [row["month"] for row in monthly]
    month_totals = [float(row["order_total"]) for row in monthly]
    axes[0].plot(months, month_totals, color="#168a78", marker="o", linewidth=2)
    axes[0].set_title("Monthly order totals")
    axes[0].set_ylabel("USD")
    axes[0].yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    axes[0].tick_params(axis="x", labelrotation=45)
    axes[0].grid(axis="y", alpha=0.25)

    status_labels = [row["status"] for row in statuses]
    status_values = [row["count"] for row in statuses]
    axes[1].barh(status_labels, status_values, color="#5b8def")
    axes[1].invert_yaxis()
    axes[1].set_title("Orders by status")
    axes[1].set_xlabel("Order count")
    axes[1].grid(axis="x", alpha=0.25)

    category_labels = [row["category"] for row in categories]
    category_values = [float(row["order_total"]) for row in categories]
    axes[2].barh(category_labels, category_values, color="#e79a45")
    axes[2].invert_yaxis()
    axes[2].set_title("Order totals by product category")
    axes[2].set_xlabel("USD (includes tax and shipping)")
    axes[2].xaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    axes[2].grid(axis="x", alpha=0.25)

    figure.tight_layout(rect=(0, 0, 1, 0.97))
    figure.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(figure)


if __name__ == "__main__":
    main()
