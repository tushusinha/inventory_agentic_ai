import csv
import os
from datetime import datetime
from config.settings import ORDERS_PATH

def place_order(product_id: str, product_name: str, quantity: int):
    os.makedirs(os.path.dirname(ORDERS_PATH), exist_ok=True)
    order_id = f"ORD-{int(datetime.utcnow().timestamp())}"

    with open(ORDERS_PATH, mode="a", newline="") as file:
        writer = csv.writer(file)
        if file.tell() == 0:  # write header if file is new
            writer.writerow(["OrderID", "ProductID", "ProductName", "Quantity", "Timestamp"])
        writer.writerow([order_id, product_id, product_name, quantity, datetime.utcnow().isoformat()])

    return order_id
