import pandas as pd
from prophet import Prophet


class DemandForecaster:
    def __init__(self, csv_file):
        """
        Expects a CSV with columns: date, product, units_sold
        """
        self.data = pd.read_csv(csv_file)

    def forecast(self, days=7):
        """
        Returns a dict: {product_name: predicted_units_for_next_days}
        """
        forecast_results = {}
        for product in self.data["product"].unique():
            product_df = self.data[self.data["product"] == product][["date", "units_sold"]].rename(
                columns={"date": "ds", "units_sold": "y"})

            model = Prophet(daily_seasonality=True)
            model.fit(product_df)

            future = model.make_future_dataframe(periods=days)
            forecast = model.predict(future)

            # Take sum over next `days` as the predicted demand
            predicted_units = int(forecast["yhat"].tail(days).sum())
            forecast_results[product] = predicted_units

        return forecast_results
