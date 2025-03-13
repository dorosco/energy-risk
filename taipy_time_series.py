import taipy as tp
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from taipy.gui import Gui, State, notify
from datetime import datetime, timedelta

# Generate some sample time series data
def generate_time_series_data():
    dates = pd.date_range(start="2023-01-01", periods=100, freq="D")
    values = np.random.randn(100).cumsum()  # Random walk data
    return pd.DataFrame({"Date": dates, "Value": values})

# Load initial data
data = generate_time_series_data()

# Matplotlib chart creation function
def create_time_series_chart(data: pd.DataFrame):
    plt.figure(figsize=(10, 5))
    plt.plot(data["Date"], data["Value"], marker="o", linestyle="-", color="b")
    plt.title("Time Series Chart")
    plt.xlabel("Date")
    plt.ylabel("Value")
    plt.grid(True)
    plt.tight_layout()
    return plt.gcf()

# Taipy GUI page definition
page = """
# Time Series Visualization

<|{data}|table|>

<|{create_time_series_chart(data)}|figure|>

<|Update Data|button|on_action=update_data|>
"""

# Function to update data dynamically
def update_data(state: State):
    notify(state, "info", "Updating data...")
    new_data = generate_time_series_data()
    state.data = new_data
    notify(state, "success", "Data updated!")

# Run the Taipy application
if __name__ == "__main__":
    gui = Gui(page)
    gui.run(title="Time Series Visualization")
