# cloud-sessions

## Order analytics dashboard

Open `dashboard.html` in a browser and choose `orders.csv` if the data does not load automatically. To load it automatically, serve this directory over HTTP (for example, run `python -m http.server 8000` here and open `http://localhost:8000/dashboard.html`).

The dashboard includes date, category, and status filters; revenue, order, average-order-value, customer, and unit metrics; monthly revenue and order-mix charts; category and city breakdowns; and a searchable recent-orders table. The CSV data is synthetic, and currency figures are in USD.