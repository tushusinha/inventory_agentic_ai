from config import settings
from agent.agent_loop import run_agent

def main():
    """
    Entry point for the Inventory Agent.
    """
    if settings.USE_LLM:
        print("\n🧠 Running Inventory Agent in **LLM MODE** using:", settings.OPENAI_MODEL)
    else:
        print("\n⚙️ Running Inventory Agent in **RULE-BASED MODE**")

    print(f"📅 Forecast horizon: {settings.FORECAST_PERIOD_DAYS} days")
    print("------------------------------------------------------")

    try:
        run_agent()
        print("\n✅ Agent run complete. Check 'logs/orders.jsonl' or open the Streamlit dashboard.\n")
    except Exception as e:
        print("\n❌ An error occurred while running the agent:")
        print(str(e))
        print("------------------------------------------------------")

if __name__ == "__main__":
    main()
