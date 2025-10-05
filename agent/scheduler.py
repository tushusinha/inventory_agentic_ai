import schedule
import time
from .agent_loop import run_agent

def start_scheduler():
    # Run daily at 5:30 PM
    schedule.every().day.at("16:23").do(run_agent)

    while True:
        schedule.run_pending()
        time.sleep(60)  # check once per minute

if __name__ == "__main__":
    start_scheduler()
