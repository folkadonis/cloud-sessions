# Order analytics project guide

This repository contains a synthetic 10,000-row order dataset, a browser-based analytics dashboard, a Python monthly delivered-orders chart, and a small email-validation utility.

## Order data

The root `orders.csv` is synthetic sample data. It contains one row per order and uses USD amounts.

| Column | Description |
| --- | --- |
| `order_id` | Unique order identifier |
| `order_date` | Order date in `YYYY-MM-DD` format |
| `customer_id` | Synthetic customer identifier |
| `product_id`, `product_name` | Product identifier and name |
| `category` | Product category |
| `quantity` | Units in the order |
| `unit_price` | Price per unit, in USD |
| `discount_amount` | Discount applied to the order, in USD |
| `tax_amount` | Tax amount, in USD |
| `shipping_fee` | Shipping charge, in USD |
| `order_total` | Order total after discount, including tax and shipping |
| `order_status` | Order state, such as Delivered, Shipped, or Processing |
| `payment_method` | Synthetic payment method |
| `shipping_city`, `shipping_state`, `shipping_country` | Shipping destination |

## Synthetic Shopkart tables

The `shopkart_data/` directory contains related synthetic files for Spark practice. Its 10,000 orders are derived from the root sample, with numeric order/customer IDs and the five columns used by the explicit Spark schema below. Companion rows retain matching order, customer, and product IDs. Regenerate the companion files from the root `orders.csv` with:

```powershell
py -3.12 shopkart_data\generate_data.py
```

| File | Records | Contents |
| --- | ---: | --- |
| `orders.csv` | 10,000 | Order ID, customer ID, order date, status, channel |
| `order_items.csv` | 10,000 | One item row per order, with quantity and amounts |
| `customers.csv` | 2,452 | Synthetic customer profiles; emails use the reserved `.invalid` domain |
| `products.csv` | 15 | Product catalog matching the orders |
| `events.jsonl` | 30,000 | Three JSON events per order |

Channels, customer profiles, inventory, and event records are fictional and reproducible. The inline `small` DataFrame in the Spark example below does not need a data file.

## Browser dashboard

Open `dashboard.html` in a browser and use **Choose CSV** to select `orders.csv`. Browsers often block automatic loading of local files, so use the file picker when opening the HTML directly.

To let the dashboard fetch the neighboring CSV automatically, start a local server from the repository root:

```powershell
python -m http.server 8000
```

Then open `http://localhost:8000/dashboard.html`.

The dashboard offers date, category, and status filters; revenue, order count, average order value, unique-customer, and unit metrics; monthly revenue, order-status, category, and city charts; and a searchable recent-orders table. Search only filters the table, not the headline metrics. Revenue totals include tax and shipping, as described by `order_total`.

## Monthly delivered-orders chart

`shopkart_analysis.py` reads an orders CSV, parses `order_date` as dates, keeps rows whose `order_status` is `Delivered`, groups them by calendar month, and saves a bar chart. Install pandas and matplotlib if they are not already available:

```powershell
python -m pip install pandas matplotlib
```

The default input is `shopkart_data/orders.csv` and the default output is `monthly_delivered_orders.png`:

```powershell
python shopkart_analysis.py
```

To analyze the sample CSV in this repository or choose another output path:

```powershell
python shopkart_analysis.py --input orders.csv --output monthly_delivered_orders.png
```

The script prints the monthly counts and the chart output path. The input CSV must contain `order_date` and `order_status`.

## PySpark setup

For local development, use Java 17 and Python 3.10 or later. Install the project dependencies in the active Python environment:

```powershell
py -3.12 -m pip install -r requirements.txt
```

`analyze_shopkart.py` checks for an installed Java 17+ runtime before starting Spark. This lets it run from VS Code even if the terminal's `JAVA_HOME` points to an older Java version.

In Google Colab, install it in a notebook cell:

```python
%pip install pyspark "pandas<3" matplotlib
```

Create a local Spark session with all available local cores:

```python
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("shopkart-day26")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "8")
    .getOrCreate()
)
sc = spark.sparkContext
```

While the session is running, the Spark UI is usually available at [http://localhost:4040](http://localhost:4040). If that port is already in use, Spark selects another port and reports it in the application logs. Stop the session when finished with `spark.stop()`.

Load the related synthetic CSV and JSONL files with an explicit schema for orders:

```python
from pathlib import Path
from pyspark.sql.types import (
    DateType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)

data_dir = Path("shopkart_data")
orders_schema = StructType([
    StructField("order_id", IntegerType()),
    StructField("customer_id", IntegerType()),
    StructField("order_date", DateType()),
    StructField("status", StringType()),
    StructField("channel", StringType()),
])

orders = spark.read.csv(
    str(data_dir / "orders.csv"), header=True, schema=orders_schema
)
items = spark.read.csv(
    str(data_dir / "order_items.csv"), header=True, inferSchema=True
)
cust = spark.read.csv(
    str(data_dir / "customers.csv"), header=True, inferSchema=True
)
prods = spark.read.csv(
    str(data_dir / "products.csv"), header=True, inferSchema=True
)
events = spark.read.json(str(data_dir / "events.jsonl"))
small = spark.createDataFrame([(1, "web"), (2, "app")], ["id", "channel"])

orders.printSchema()
orders.show(3, truncate=False)
print(orders.count(), items.count(), events.count())
```

Run the complete local analysis from the repository root:

```powershell
py -3.12 shopkart_data\analyze_shopkart.py
```

The script loads all five files, prints schemas, sample rows, and counts, then uses Spark aggregations to calculate monthly order totals, status counts, and category totals. It saves a three-panel visualization to `shopkart_data\order_analytics.png` by default. Override the destination with `--output`.

Use `--keep-ui` to leave the Spark UI open after the charts are saved; press Enter in the terminal to stop the local session:

```powershell
py -3.12 shopkart_data\analyze_shopkart.py --keep-ui
```

## Email validation utility

`email_validator.py` provides `validate_email(email: Optional[str]) -> bool`. It accepts a basic email shape with a local part, `@`, domain, and a two-or-more-letter suffix. It returns `False` for non-string values such as `None`. This lightweight regular expression is for basic input checks, not full standards validation or proof that an address exists.

Run the unit tests, which cover a valid address, a missing `@`, a missing domain, and `None`:

```powershell
python -m unittest test_email_validator.py
```
