import os
import json
import random
import pandas as pd
from datetime import datetime, timedelta
from config import settings

# Ensure data directory exists
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# File paths
sales_file = os.path.join(DATA_DIR, "sales_history.csv")
stock_file = os.path.join(DATA_DIR, "current_stock.json")
budget_file = os.path.join(DATA_DIR, "budget.json")
orders_file = os.path.join("logs", "orders.jsonl")

# Define grocery products
products = [
    "Organic Milk 1L",
    "Whole Wheat Bread",
    "Free-range Eggs 12-pack",
    "Greek Yogurt 500g",
    "Almond Butter 250g",
    "Spinach 250g"
]

# Generate 90 days of sales data
end_date = datetime.now()
start_date = end_date - timedelta(days=89)
dates = pd.date_range(start=start_date, end=end_date).strftime("%Y-%m-%d")

sales_records = []
for date in dates:
    for product in products:
        base_sales = {
            "Organic Milk 1L": 5,
            "Whole Wheat Bread": 3,
            "Free-range Eggs 12-pack": 8,
            "Greek Yogurt 500g": 4,
            "Almond Butter 250g": 2,
            "Spinach 250g": 2
        }[product]
        fluctuation = random.randint(-1, 2)
        sales_records.append({
            "date": date,
            "product": product,
            "units_sold": max(1, base_sales + fluctuation)
        })

pd.DataFrame(sales_records).to_csv(sales_file, index=False)

# Stock data (same as your earlier JSON)
stock_data = {
    "Organic Milk 1L": {"stock": 48, "max_stock": 100},
    "Whole Wheat Bread": {"stock": 38, "max_stock": 50},
    "Free-range Eggs 12-pack": {"stock": 74, "max_stock": 30},
    "Greek Yogurt 500g": {"stock": 0, "max_stock": 20},
    "Almond Butter 250g": {"stock": 2, "max_stock": 10},
    "Spinach 250g": {"stock": 10, "max_stock": 15}
}
with open(stock_file, "w") as f:
    json.dump(stock_data, f, indent=2)

# Budget data (same as before)
budget_data = {
    "total_budget": settings.TOTAL_BUDGET,
    "used_budget": 0,
    "prices": {
        "Organic Milk 1L": 1.5,
        "Whole Wheat Bread": 1.0,
        "Free-range Eggs 12-pack": 2.5,
        "Greek Yogurt 500g": 3.0,
        "Almond Butter 250g": 4.0,
        "Spinach 250g": 1.2
    }
}
with open(budget_file, "w") as f:
    json.dump(budget_data, f, indent=2)

# Clear previous orders
if os.path.exists(orders_file):
    open(orders_file, "w").close()

print("✅ Data generation complete!")
print("📈 90 days of sales history created.")
print("🧾 Stock and budget files refreshed.")
print("🧹 Cleared existing orders.jsonl file.")
