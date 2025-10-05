import json
import re
from datetime import datetime
from openai import OpenAI
from config import settings
from tools.replenishment_decider import decide_replenishment

# Initialize OpenAI client
client = OpenAI(api_key=settings.OPENAI_API_KEY)


def llm_decision(product_name, forecast, stock, reorder_point, budget, unit_price=1.0):
    """
    LLM-assisted replenishment logic that mirrors the rule-based structure.
    If OpenAI API fails, falls back to the rule-based approach.
    Returns a structured decision dict for unified downstream handling.
    """
    prompt = f"""
    You are an autonomous inventory manager AI helping decide whether to reorder a product.

    Product: {product_name}
    Forecasted demand (next {settings.FORECAST_PERIOD_DAYS} days): {forecast}
    Current stock: {stock}
    Reorder point: {reorder_point}
    Budget available: {budget} (in currency units)
    Unit price: {unit_price}

    Decision Rules:
    1. Reorder only if forecasted demand + 10% safety margin exceeds current stock.
    2. Do not exceed the available budget.
    3. If budget is too low for full replenishment, order as many units as possible within budget.
    4. If stock is sufficient for forecasted demand, do not reorder.

    Respond in strict JSON only, using this schema:
    {{
        "Reorder": true or false,
        "OrderQty": integer,
        "Reason": "short explanation"
    }}
    """

    try:
        response = client.chat.completions.create(
            model=settings.OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        content = response.choices[0].message.content.strip()

        # Remove code fences if they exist
        clean_content = re.sub(r"^```json\s*|\s*```$", "", content, flags=re.DOTALL)

        decision = json.loads(clean_content)

        reorder = bool(decision.get("Reorder", False))
        qty = int(decision.get("OrderQty", 0))
        reason = decision.get("Reason", "No reason provided")

        decision_type = "ORDER_PLACED" if reorder and qty > 0 else "NO_ORDER"
        cost = qty * unit_price

        decision_record = {
            "timestamp": datetime.now().isoformat(),
            "date": datetime.now().date().isoformat(),
            "product": product_name,
            "decision": decision_type,
            "reason": reason,
            "predicted_demand": forecast,
            "stock": stock,
            "quantity": qty,
            "unit_price": unit_price,
            "cost": cost,
            "mode": "LLM"
        }

        return decision_record

    except Exception as e:
        # Graceful fallback — log fallback reason and use rule-based decision
        print(f"[LLM ERROR] Falling back to rule-based decision: {e}")

        fallback_decision = decide_replenishment(
            forecasted_demand={product_name: forecast},
            stock_file="data/current_stock.json",
            budget_file="data/budget.json"
        )[0]  # Returns a list; take first entry

        fallback_decision["mode"] = "RULE_BASED_FALLBACK"
        fallback_decision["reason"] += f" (LLM error: {str(e)})"

        return fallback_decision
