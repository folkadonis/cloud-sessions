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

## Email validation utility

`email_validator.py` provides `validate_email(email: Optional[str]) -> bool`. It accepts a basic email shape with a local part, `@`, domain, and a two-or-more-letter suffix. It returns `False` for non-string values such as `None`. This lightweight regular expression is for basic input checks, not full standards validation or proof that an address exists.

Run the unit tests, which cover a valid address, a missing `@`, a missing domain, and `None`:

```powershell
python -m unittest test_email_validator.py
```
