import json
from datetime import datetime, timezone
import pytz
from pathlib import Path

# UK timezone
UK_TZ = pytz.timezone("Europe/London")

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

TEXT_LOG_FILE = LOG_DIR / "orders.log"
JSON_LOG_FILE = LOG_DIR / "orders.jsonl"


def log_order_event(product, decision, reason, predicted_demand=None, stock=None, quantity=None, mode=None):
    """Log a single order decision with timestamp."""
    # Use local UK time
    utc_now = datetime.utcnow().replace(tzinfo=timezone.utc)
    local_now = utc_now.astimezone(UK_TZ)

    timestamp = local_now.isoformat()

    event = {
        "timestamp": timestamp,
        "date": local_now.strftime("%Y-%m-%d"),
        "product": product,
        "decision": decision,
        "reason": reason,
        "predicted_demand": predicted_demand,
        "stock": stock,
        "quantity": quantity,
    }

    # Append JSON log
    with open(JSON_LOG_FILE, "a") as f:
        f.write(json.dumps(event) + "\n")

    # Append human-readable log
    with open(TEXT_LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] Product={product} Decision={decision} Reason={reason}\n")

    print(f"✅ Logged decision: {decision} for {product} at {timestamp}")


def log_orders(decisions):
    """Log multiple order decisions at once."""
    for d in decisions:
        log_order_event(
            product=d.get("product"),
            decision=d.get("decision"),
            reason=d.get("reason"),
            predicted_demand=d.get("predicted_demand"),
            stock=d.get("stock"),
            quantity=d.get("quantity")
        )


def read_logs():
    """Read all JSON log entries."""
    if not JSON_LOG_FILE.exists():
        return []
    with open(JSON_LOG_FILE, "r") as f:
        return [json.loads(line.strip()) for line in f]


def clear_logs():
    """Clear both JSON and text logs."""
    if JSON_LOG_FILE.exists():
        JSON_LOG_FILE.unlink()
        JSON_LOG_FILE.touch()
    if TEXT_LOG_FILE.exists():
        TEXT_LOG_FILE.unlink()
        TEXT_LOG_FILE.touch()
