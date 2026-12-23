"""Generate synthetic Shopkart tables linked to the root orders.csv sample."""

import csv
import json
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent
SEED = 20261223


def write_csv(filename: str, fieldnames: list[str], rows: list[dict]) -> None:
    """Write rows to a UTF-8 CSV in the Shopkart data directory."""
    with (DATA_DIR / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate() -> None:
    """Create related, reproducible orders, items, customers, products, and events."""
    rng = random.Random(SEED)
    channels = ["web", "app", "store", "marketplace"]
    first_names = [
        "Alex", "Avery", "Casey", "Dakota", "Emery", "Finley", "Jamie",
        "Jordan", "Kai", "Logan", "Morgan", "Parker", "Quinn", "Reese",
        "Riley", "Robin", "Rowan", "Sage", "Skyler", "Taylor",
    ]
    last_names = [
        "Adams", "Bennett", "Brooks", "Carter", "Chen", "Diaz", "Ellis",
        "Foster", "Gray", "Hayes", "Hill", "James", "Kim", "Lee", "Morgan",
        "Patel", "Reed", "Rivera", "Taylor", "Young",
    ]
    segments = ["Standard", "Plus", "VIP"]

    with (ROOT / "orders.csv").open(
        newline="", encoding="utf-8-sig"
    ) as file:
        source_orders = list(csv.DictReader(file))
    if not source_orders:
        raise ValueError("The root orders.csv has no order records.")

    orders = []
    items = []
    products = {}
    customers = {}
    for index, source in enumerate(source_orders, 1):
        order_id = int(source["order_id"].split("-")[-1])
        customer_id = int(source["customer_id"].split("-")[-1])
        product_id = int(source["product_id"].replace("P", ""))
        order_date = datetime.strptime(source["order_date"], "%Y-%m-%d").date()
        channel = rng.choice(channels)

        orders.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "order_date": order_date.isoformat(),
                "status": source["order_status"],
                "channel": channel,
            }
        )
        items.append(
            {
                "item_id": index,
                "order_id": order_id,
                "product_id": product_id,
                "quantity": source["quantity"],
                "unit_price": source["unit_price"],
                "discount_amount": source["discount_amount"],
                "tax_amount": source["tax_amount"],
                "shipping_fee": source["shipping_fee"],
                "line_total": source["order_total"],
            }
        )
        products[product_id] = {
            "product_id": product_id,
            "product_name": source["product_name"],
            "category": source["category"],
            "unit_price": source["unit_price"],
            "stock_quantity": rng.randint(8, 500),
            "active": "true",
        }

        if customer_id not in customers:
            customers[customer_id] = {
                "customer_id": customer_id,
                "first_name": first_names[(customer_id * 7) % len(first_names)],
                "last_name": last_names[(customer_id * 11) % len(last_names)],
                "email": f"customer{customer_id:05d}@example.invalid",
                "signup_date": (
                    order_date - timedelta(days=rng.randint(30, 900))
                ).isoformat(),
                "city": source["shipping_city"],
                "state": source["shipping_state"],
                "country": source["shipping_country"],
                "segment": segments[(customer_id * 13) % len(segments)],
            }
        else:
            signup_date = datetime.strptime(
                customers[customer_id]["signup_date"], "%Y-%m-%d"
            ).date()
            if order_date < signup_date:
                customers[customer_id]["signup_date"] = (
                    order_date - timedelta(days=30)
                ).isoformat()

    write_csv(
        "orders.csv",
        ["order_id", "customer_id", "order_date", "status", "channel"],
        orders,
    )
    write_csv(
        "order_items.csv",
        [
            "item_id", "order_id", "product_id", "quantity", "unit_price",
            "discount_amount", "tax_amount", "shipping_fee", "line_total",
        ],
        items,
    )
    write_csv(
        "customers.csv",
        [
            "customer_id", "first_name", "last_name", "email", "signup_date",
            "city", "state", "country", "segment",
        ],
        sorted(customers.values(), key=lambda row: row["customer_id"]),
    )
    write_csv(
        "products.csv",
        [
            "product_id", "product_name", "category", "unit_price",
            "stock_quantity", "active",
        ],
        sorted(products.values(), key=lambda row: row["product_id"]),
    )

    with (DATA_DIR / "events.jsonl").open("w", encoding="utf-8") as file:
        for order in orders:
            base_date = date.fromisoformat(order["order_date"])
            events = [
                ("order_created", datetime.combine(base_date, time(9, 0))),
                ("payment_authorized", datetime.combine(base_date, time(9, 5))),
                (
                    "status_updated",
                    datetime.combine(
                        base_date + timedelta(days=rng.randint(0, 5)),
                        time(10, 0),
                    ),
                ),
            ]
            for event_index, (event_type, event_time) in enumerate(events, 1):
                record = {
                    "event_id": f"EVT-{order['order_id']:06d}-{event_index}",
                    "order_id": order["order_id"],
                    "customer_id": order["customer_id"],
                    "event_type": event_type,
                    "event_timestamp": event_time.isoformat() + "Z",
                    "channel": order["channel"],
                    "status": (
                        order["status"] if event_type == "status_updated" else None
                    ),
                }
                file.write(json.dumps(record, separators=(",", ":")) + "\n")

    print(
        "Generated {} orders, {} items, {} customers, {} products, and {} events "
        "in {}.".format(
            len(orders),
            len(items),
            len(customers),
            len(products),
            len(orders) * 3,
            DATA_DIR,
        )
    )


if __name__ == "__main__":
    generate()
