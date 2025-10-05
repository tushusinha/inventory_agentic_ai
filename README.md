# 🧠 Inventory Agentic AI

An **autonomous inventory management system** that forecasts demand, decides stock replenishment (using rule-based logic or LLMs), and logs all actions for visualization through a live dashboard. This project demonstrates an Agentic AI system for inventory management.
The AI agent continuously monitors product demand, stock levels, and budget constraints to make autonomous restocking decisions. It uses a forecasting model to predict demand, reasons about trade-offs (e.g., overstock vs understock), and records every decision with context and justification.
Through this perception–reasoning–action loop, the agent operates independently, explains its choices, and learns from historical outcomes — a practical example of agentic AI in supply chain automation.

### ⚡️ Quick Commands
#### 1️⃣ Create and activate virtual environment
    python3 -m venv .venv
    source .venv/bin/activate  # (on Windows: .venv\Scripts\activate)

#### 2️⃣ Install dependencies
    pip install -r requirements.txt

#### 3️⃣ Generate synthetic sales, stock, and budget data
    python generate_sales_history.py

#### 4️⃣ Run the agent (rule-based or LLM)
    python main.py

#### 5️⃣ Launch Streamlit dashboard
    streamlit run ui/dashboard.py

### 📁 Project Structure
    inventory_agentic_ai/
    │
    ├── agent/
    │   ├── agent_loop.py              # Main orchestration loop (LLM or rule-based)
    │   ├── scheduler.py               # (Optional) periodic scheduling logic
    │   └── tools.py                   # Shared utilities and decision helpers
    │
    ├── config/
    │   └── settings.py                # Global configuration & environment setup
    │
    ├── data/
    │   ├── budget.json                # Budget configuration
    │   ├── current_stock.json         # Current stock levels
    │   └── sales_history.csv          # Sales data used for forecasting
    │
    ├── logs/
    │   ├── orders.jsonl               # Structured decision log (for analysis)
    │   └── orders.log                 # Human-readable log
    │
    ├── models/
    │   └── demand_forecaster.py       # Prophet-based demand forecasting
    │
    ├── orders/
    │   └── orders_log.csv             # Consolidated order logs
    │
    ├── tools/
    │   ├── replenishment_decider.py   # Rule-based replenishment logic
    │   └── supplier_api.py            # Supplier API simulation/integration
    │
    ├── ui/
    │   └── dashboard.py               # Streamlit dashboard visualization
    │
    ├── utils/
    │   ├── logger.py                  # Centralized logging setup
    │
    ├── .env                           # Environment variables (e.g. API keys)
    ├── generate_sales_history.py      # Synthetic data generation
    ├── main.py                        # Legacy entry point
    ├── requirements.txt
    └── README.md

### 🧩 System Architecture Overview
     ┌──────────────────────────┐
     │        Data Layer        │
     │  (sales, stock, budget)  │
     └────────────┬─────────────┘
                  │
                  ▼
     ┌──────────────────────────┐
     │   Forecasting Module     │
     │  models/demand_forecaster│
     └────────────┬─────────────┘
                  │ demand
                  ▼
     ┌──────────────────────────┐
     │  Decision Layer (Agent)  │
     │ agent/agent_loop.py      │
     │ ├─ Rule-based logic       │
     │ └─ LLM decision (optional)│
     └────────────┬─────────────┘
                  │ order decision
                  ▼
     ┌──────────────────────────┐
     │  Supplier Interaction    │
     │ tools/supplier_api.py    │
     └────────────┬─────────────┘
                  │ confirmation
                  ▼
     ┌──────────────────────────┐
     │  Logging & Audit Trail   │
     │ utils/logger.py + logs/* │
     └────────────┬─────────────┘
                  │
                  ▼
     ┌──────────────────────────┐
     │  Dashboard Visualization │
     │ ui/dashboard.py (Streamlit)│
     └──────────────────────────┘
### 🤖 Features
* Demand Forecasting — Uses Facebook Prophet to forecast product demand
* Rule-Based Replenishment — Orders based on stock, demand, and budget
* LLM Decision Mode — Switch to OpenAI-powered reasoning (USE_LLM=True)
* Dynamic Logging — Logs all decisions in both .jsonl and .log formats
* Interactive Dashboard — Streamlit UI with charts and filters

### 🔁 API & Data Flow
| Step | Component                 | Description                                                                                  |
|:----:|:--------------------------|:---------------------------------------------------------------------------------------------|
| 1️⃣  | generate_sales_history.py | 🗂️ Creates or updates synthetic datasets for stock, sales, and budget.                      |
| 2️⃣  | demand_forecaster.py      | 📈 Uses Prophet to forecast demand for each product over the next period.                    |
| 3️⃣  | replenishment_decider.py  | 🤖 Applies rule-based logic (or calls LLM) to decide replenishment quantity.                 |
| 4️⃣  | agent_loop.py             | 🔄 Orchestrates the entire process: loads data → forecasts → makes decisions → logs results. |
| 5️⃣  | supplier_api.py           | 📦 Simulates supplier confirmation (can be replaced by a real supplier API).                 |
| 6️⃣  | logger.py                 | 📝 Logs structured and human-readable order data.                                            |
| 7️⃣  | dashboard.py              | 📊 Loads logs to visualize demand, stock, and decisions.                                     |

### ⚙️ Configuration
You can control runtime behaviour from config/settings.py:

    OPENAI_MODEL = "gpt-4o-mini" 
    FORECAST_PERIOD_DAYS = 7
    ORDER_THRESHOLD = 50

And toggle LLM usage with environment variables:

    USE_LLM=true
    OPENAI_API_KEY=sk-xxxxxx

### 📊 Dashboard Views
The Streamlit dashboard includes:
* Decision Summary – Orders placed vs skipped
* Trends Over Time – Daily decision history
* Demand vs Stock per Product – Visual correlation
* Run History Table – Detailed JSONL logs

Run it via:

    streamlit run ui/dashboard.py

### 🧪 Example Run
When executed, the system logs outcomes such as:

| Decision Type     | Description                             |
|:------------------|:----------------------------------------|
| ✅ ORDER_PLACED    | Full order placed within budget         |
| ⚠️ PARTIAL_ORDER  | Order reduced due to budget constraints |
| ❌ BUDGET_EXCEEDED | No order made; insufficient budget      |
| 🟢 NO_ORDER       | Stock sufficient; no need to reorder    |

Logs are saved to:

    logs/orders.jsonl
    logs/orders.log
    orders/orders_log.csv

### 🚀 Future Enhancements

- [x] ✅ Integrate with a real supplier API
- [x] ✅ Implement LLM “rationale logging” (why a decision was made)
- [ ] 🚧 Add scheduling with agent/scheduler.py
- [ ] 🚧 Extend dashboard with budget tracking and forecast visualizations