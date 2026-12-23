---
name: order-analytics-dashboard
description: Generate or analyze synthetic order datasets and build a useful interactive dashboard for them. Use when asked to create sample orders data, visualize order or sales performance, or make a dashboard from an orders CSV.
---

# Order analytics dashboard

Create a synthetic order dataset and an interactive dashboard that explains it. Adapt to the user's existing project and data instead of replacing their stack or files unnecessarily.

## Workflow

1. Inspect the repository and any existing orders data or dashboard. Reuse its framework, naming, and visual conventions when present.
2. If the user supplied a dataset, use it as the source of truth. If they asked for generated data but omitted the schema or size, make a practical assumption and state it; use one CSV row per order and synthetic, non-identifying values.
3. Generate the requested number of rows with stable IDs, valid dates, consistent numeric formats, and internally coherent order totals. Include useful fields such as order/customer IDs, date, product/category, quantity, unit price, discount, tax, shipping, total, status, payment method, and shipping location as appropriate. Never use real personal data.
4. Build a responsive dashboard that loads the dataset directly or offers a clear CSV file picker. Avoid adding external dependencies when a small local implementation is sufficient.
5. Add meaningful summaries and visualizations, such as revenue, order count, average order value, unique customers, units sold, revenue over time, status mix, category performance, and geographic breakdowns. Add useful date and category/status filters plus a searchable recent-orders table.
6. Make metric definitions clear. For example, state whether revenue includes tax and shipping. Search within the detail table should not unexpectedly change headline metrics.
7. Document how to open the dashboard and load the data. Validate the exact row count, data parsing, key calculations, filter behavior, and dashboard rendering with the smallest relevant checks.

## Defaults and guardrails

- For a simple repository without an app scaffold, prefer a standalone HTML dashboard that can load a neighboring CSV when served locally and has a file-picker fallback for direct browser use.
- Use a seeded generator for reproducible synthetic records. Do not silently overwrite an existing dataset or dashboard; inspect and preserve existing content, or choose a distinct output path.
- Keep financial calculations in decimal-safe arithmetic during generation and round amounts to two decimal places. Ensure the total reconciles with the documented components.
- Treat the dataset as fictional, including customer IDs and locations. Label it synthetic in the dashboard or accompanying documentation.
- Do not commit or push changes unless the user asks.
