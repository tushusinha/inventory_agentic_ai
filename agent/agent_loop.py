import json
from datetime import datetime
from models.demand_forecaster import DemandForecaster
from tools.replenishment_decider import decide_replenishment
from agent.tools import llm_decision
from utils.logger import log_order_event
from config import settings

# Toggle between RULE-BASED or LLM-BASED decisions
USE_LLM = settings.USE_LLM


def run_agent():
    # Forecast demand for all products
    forecaster = DemandForecaster("data/sales_history.csv")
    forecasted_demand = forecaster.forecast(days=7)

    # Load stock and budget
    with open("data/current_stock.json") as f:
        stock_data = json.load(f)
    with open("data/budget.json") as f:
        budget_data = json.load(f)

    total_budget = budget_data.get("total_budget", 0)
    used_budget = budget_data.get("used_budget", 0)
    remaining_budget = total_budget - used_budget
    prices = budget_data.get("prices", {})

    decisions = []

    if USE_LLM:
        # ------------------------------
        # LLM mode
        # ------------------------------
        print("🔮 Running in LLM Decision Mode...")

        for product, predicted_units in forecasted_demand.items():
            stock_info = stock_data.get(product, {"stock": 0, "max_stock": 100})
            stock = stock_info["stock"]
            max_stock = stock_info["max_stock"]
            reorder_point = max_stock // 2  # Example heuristic
            unit_price = prices.get(product, 1.0)

            # Get decision from LLM
            decision = llm_decision(
                product_name=product,
                forecast=predicted_units,
                stock=stock,
                reorder_point=reorder_point,
                budget=remaining_budget,
                unit_price=unit_price
            )

            # Apply updates (only if quantity > 0)
            qty = decision["quantity"]
            cost = decision["cost"]

            stock_data[product]["stock"] = stock + qty
            used_budget += cost
            remaining_budget = total_budget - used_budget

            # Persist log to orders.jsonl
            with open("logs/orders.jsonl", "a") as f:
                f.write(json.dumps(decision) + "\n")

            # Log event for UI dashboard
            log_order_event(
                decision=decision["decision"],
                reason=decision["reason"],
                predicted_demand=decision["predicted_demand"],
                stock=decision["stock"],
                quantity=decision["quantity"],
                product=decision["product"],
                mode="LLM"
            )

            decisions.append(decision)

        # Save updated stock and budget
        with open("data/current_stock.json", "w") as f:
            json.dump(stock_data, f, indent=2)
        budget_data["used_budget"] = used_budget
        with open("data/budget.json", "w") as f:
            json.dump(budget_data, f, indent=2)

    else:
        # ------------------------------
        # Rule-based mode
        # ------------------------------
        print("⚙️ Running in Rule-Based Decision Mode...")

        decisions = decide_replenishment(
            forecasted_demand=forecasted_demand,
            stock_file="data/current_stock.json",
            budget_file="data/budget.json",
            orders_file="logs/orders.jsonl"
        )

        for d in decisions:
            log_order_event(
                decision=d["decision"],
                reason=d["reason"],
                predicted_demand=d["predicted_demand"],
                stock=d["stock"],
                quantity=d["quantity"],
                product=d["product"],
                mode="RULE_BASED"
            )

    print(f"\n✅ Run complete — total decisions: {len(decisions)}")
