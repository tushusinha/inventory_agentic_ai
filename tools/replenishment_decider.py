import json
from datetime import datetime

def decide_replenishment(forecasted_demand: dict, stock_file: str, budget_file: str, orders_file: str = "orders.jsonl"):
    """
    Decide order quantities per product based on forecast, current stock, and budget.
    Updates stock and budget files after decisions.
    Logs all decisions to orders.jsonl.
    """
    # Load current stock and budget
    with open(stock_file, "r") as f:
        current_stock = json.load(f)

    with open(budget_file, "r") as f:
        budget = json.load(f)

    total_budget = budget.get("total_budget", 0)
    used_budget = budget.get("used_budget", 0)
    prices = budget.get("prices", {})

    remaining_budget = total_budget - used_budget
    decisions = []

    for product, predicted_units in forecasted_demand.items():
        # Get stock info
        stock_info = current_stock.get(product, {"stock": 0, "max_stock": 100})
        stock = stock_info.get("stock", 0)
        max_stock = stock_info.get("max_stock", 100)
        unit_price = prices.get(product, 1.0)

        # How many units needed to meet demand
        quantity_needed = max(predicted_units - stock, 0)

        # Decision logic
        if quantity_needed == 0:
            decision = "NO_ORDER"
            reason = "Stock sufficient, predicted demand low"
            quantity_ordered = 0
        elif quantity_needed * unit_price > remaining_budget:
            if remaining_budget >= unit_price:
                quantity_ordered = int(remaining_budget // unit_price)
                decision = "PARTIAL_ORDER"
                reason = "High predicted demand but limited remaining budget"
            else:
                quantity_ordered = 0
                decision = "BUDGET_EXCEEDED"
                reason = "Not enough budget for any order"
        else:
            # Normal order
            quantity_ordered = min(quantity_needed, max_stock - stock)
            decision = "ORDER_PLACED"
            reason = "Stock below demand, order placed"

        # Update remaining budget and stock
        cost = quantity_ordered * unit_price
        used_budget += cost
        remaining_budget -= cost
        current_stock[product]["stock"] = stock + quantity_ordered

        # Log decision
        decisions.append({
            "timestamp": datetime.now().isoformat(),
            "date": datetime.now().date().isoformat(),
            "product": product,
            "decision": decision,
            "reason": reason,
            "predicted_demand": predicted_units,
            "stock": stock,
            "quantity": quantity_ordered,
            "unit_price": unit_price,
            "cost": cost
        })

    # Save updated stock
    with open(stock_file, "w") as f:
        json.dump(current_stock, f, indent=2)

    # Save updated budget
    budget["used_budget"] = used_budget
    with open(budget_file, "w") as f:
        json.dump(budget, f, indent=2)

    # Append decisions to orders.jsonl
    with open(orders_file, "a") as f:
        for d in decisions:
            f.write(json.dumps(d) + "\n")

    return decisions
