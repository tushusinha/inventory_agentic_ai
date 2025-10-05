import streamlit as st
import json
from pathlib import Path
import pandas as pd
import plotly.express as px

LOG_FILE = Path("logs/orders.jsonl")

st.set_page_config(page_title="Inventory Agent Dashboard", layout="wide")
st.title("🛒 Inventory AI Agent Dashboard")

# Define color mapping for decision types
DECISION_COLORS = {
    "ORDER_PLACED": "green",
    "PARTIAL_ORDER": "orange",
    "BUDGET_EXCEEDED": "red",
    "NO_ORDER": "gray"
}

if LOG_FILE.exists():
    with open(LOG_FILE, "r") as f:
        lines = [json.loads(line) for line in f.readlines()]

    if lines:
        df = pd.DataFrame(lines)

        # Parse timestamps safely
        df["timestamp"] = pd.to_datetime(df["timestamp"], format="ISO8601", utc=True, errors="coerce")
        df = df.dropna(subset=["timestamp"])
        df["timestamp"] = df["timestamp"].dt.tz_convert("Europe/London")
        df = df.sort_values("timestamp", ascending=False)

        # Sidebar filters
        st.sidebar.header("Filters")
        products = df["product"].unique().tolist()
        decisions = df["decision"].unique().tolist()

        selected_products = st.sidebar.multiselect("Select Products", products, default=products)
        selected_decisions = st.sidebar.multiselect("Select Decision Types", decisions, default=decisions)

        filtered_df = df[(df["product"].isin(selected_products)) & (df["decision"].isin(selected_decisions))]

        if filtered_df.empty:
            st.info("No records match the selected filters.")
        else:
            # Latest run
            latest = filtered_df.iloc[0]
            st.subheader("📊 Latest Run")
            formatted_time = latest['timestamp'].strftime('%d-%m-%Y %H:%M:%S')
            st.write(f"**Time:** {formatted_time}")

            # st.write(f"**Product:** {latest.get('product', 'N/A')}")
            # st.write(f"**Decision:** {latest['decision']}")
            # st.write(f"**Reason:** {latest['reason']}")
            # if latest.get("quantity") is not None:
            #     st.write(f"**Quantity Ordered:** {latest['quantity']}")
            # if latest.get("predicted_demand") is not None:
            #     st.write(f"**Predicted Demand:** {latest['predicted_demand']}")
            # if latest.get("stock") is not None:
            #     st.write(f"**Stock:** {latest['stock']}")

        # -----------------------------
        # Decision Summary Chart
        # -----------------------------
        st.subheader("📊 Decision Summary")
        summary_df = filtered_df["decision"].value_counts().reset_index()
        summary_df.columns = ["decision", "count"]
        summary_df["color"] = summary_df["decision"].map(DECISION_COLORS)

        fig_summary = px.bar(
            summary_df,
            x="decision",
            y="count",
            color="decision",
            color_discrete_map=DECISION_COLORS,
            text="count",
            title="Decision Summary"
        )
        fig_summary.update_layout(showlegend=False, yaxis_title="Count")
        st.plotly_chart(fig_summary, use_container_width=True)

        # -----------------------------
        # Decision Trends Over Time
        # -----------------------------
        # 📊 Decision Trends Over Time
        st.subheader("📊 Decision Trends Over Time")

        # Keep full timestamp for accurate grouping
        trend_data = filtered_df.groupby([filtered_df["timestamp"], "decision"]).size().unstack(fill_value=0)

        # Convert to long format for Plotly
        trend_df = trend_data.reset_index().melt(
            id_vars="timestamp", var_name="decision", value_name="count"
        )

        # Map colors
        trend_df["color"] = trend_df["decision"].map(DECISION_COLORS)

        # Format timestamp for display (optional, X-axis labels)
        trend_df["timestamp_str"] = trend_df["timestamp"].dt.strftime("%d-%m-%Y %H:%M:%S")

        # Create bar chart
        fig_trends = px.bar(
            trend_df,
            x="timestamp_str",  # use formatted string for X-axis
            y="count",
            color="decision",
            color_discrete_map=DECISION_COLORS,
            text="count",
            title="Decision Trends Over Time"
        )

        fig_trends.update_layout(
            barmode="stack",
            xaxis_title="Date",
            yaxis_title="Count",
            xaxis_tickangle=-45  # optional: rotate X-axis labels for readability
        )

        st.plotly_chart(fig_trends, use_container_width=True)

        # Highlight low-stock products
        def highlight_low_stock(row):
            if row["stock"] < row["predicted_demand"]:
                return ["font-weight: regular; color: #ddd"]*len(row)
            return [""]*len(row)

        st.subheader("📜 Run History")
        # Sort the data by timestamp (newest first) and reset index
        sorted_df = (
            filtered_df[["timestamp", "product", "decision", "reason", "predicted_demand", "stock", "quantity"]]
            .sort_values(by="timestamp", ascending=False)
            .reset_index(drop=True)
        )

        # Format timestamp nicely
        sorted_df["timestamp"] = sorted_df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")

        st.dataframe(
            sorted_df.style.apply(highlight_low_stock, axis=1),
            use_container_width=True
        )

        # # Demand vs Stock chart
        # if "predicted_demand" in filtered_df.columns and "stock" in filtered_df.columns:
        #     st.subheader("📈 Demand vs Stock Over Time")
        #     chart_data = filtered_df[["timestamp", "predicted_demand", "stock"]].set_index("timestamp")
        #     st.line_chart(chart_data)

        st.subheader("📊 Demand vs Stock Comparison")
        bar_df = filtered_df.groupby("product")[["predicted_demand", "stock"]].last().reset_index()
        melted = bar_df.melt(id_vars="product", var_name="Metric", value_name="Value")

        fig_bar = px.bar(
            melted,
            x="product",
            y="Value",
            color="Metric",
            barmode="group",
            title="Predicted Demand vs Current Stock per Product"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    else:
        st.info("No logs yet.")
else:
    st.warning("No log file found. Run the agent at least once.")
