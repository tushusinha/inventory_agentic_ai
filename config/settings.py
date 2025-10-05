# Central configuration for agentic inventory project
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Paths
DATA_PATH = "data/"
ORDERS_PATH = "orders/orders_log.csv"
LOG_FILE = "logs/orders.log"

# Supplier API (simulated)
SUPPLIER_API_ENDPOINT = "simulated://supplier_api"

# Logging
LOG_LEVEL = "INFO"

# Forecasting
FORECAST_PERIOD_DAYS = 7

# OpenAI Config
OPENAI_MODEL = "gpt-4o-mini"
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Minimum units to trigger order
ORDER_THRESHOLD = 50

# Total budget
TOTAL_BUDGET = 100

# --- Mode toggle for agent ---
USE_LLM = os.getenv("USE_LLM", "false").lower() == "true"