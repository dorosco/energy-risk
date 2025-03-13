import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import taipy as tp
from taipy.gui import Gui, notify

# Generate sample time series data
def generate_timeseries_data():
    # Create date range for the past 30 days
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Generate sample values with some randomness
    base_value = 100
    trend = np.linspace(0, 20, len(date_range))  # Upward trend
    seasonality = 15 * np.sin(np.linspace(0, 4*np.pi, len(date_range)))  # Seasonal pattern
    noise = np.random.normal(0, 5, len(date_range))  # Random noise
    
    values = base_value + trend + seasonality + noise
    
    # Create DataFrame
    df = pd.DataFrame({
        'date': date_range,
        'value': values
    })
    
    return df

# Initial data
data = generate_timeseries_data()
selected_range = (data['date'].min(), data['date'].max())
chart_type = "Line"
show_moving_avg = False
moving_avg_window = 5

# Function to create the matplotlib figure
def create_chart(data, date_range, chart_type, show_moving_avg, window_size):
    # Filter data based on selected date range
    filtered_data = data[(data['date'] >= date_range[0]) & (data['date'] <= date_range[1])]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Plot data based on chart type
    if chart_type == "Line":
        ax.plot(filtered_data['date'], filtered_data['value'], 'b-', label='Original Data')
    elif chart_type == "Scatter":
        ax.scatter(filtered_data['date'], filtered_data['value'], color='blue', label='Original Data')
    elif chart_type == "Bar":
        ax.bar(filtered_data['date'], filtered_data['value'], color='blue', label='Original Data', width=0.8)
    
    # Add moving average if selected
    if show_moving_avg:
        # Calculate moving average
        moving_avg = filtered_data['value'].rolling(window=window_size).mean()
        ax.plot(filtered_data['date'], moving_avg, 'r-', label=f'{window_size}-day Moving Average')
    
    # Customize the chart
    ax.set_title('Time Series Data Visualization')
    ax.set_xlabel('Date')
    ax.set_ylabel('Value')
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend()
    
    # Format date axis
    fig.autofmt_xdate()
    
    plt.tight_layout()
    return fig

# Create the initial chart
chart = create_chart(data, selected_range, chart_type, show_moving_avg, moving_avg_window)

# Callback for date range change
def on_date_range_change(state):
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)

# Callback for chart type change
def on_chart_type_change(state):
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)

# Callback for moving average toggle
def on_moving_avg_toggle(state):
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)

# Callback for moving average window change
def on_window_change(state):
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)

# Callback to refresh data
def on_refresh(state):
    state.data = generate_timeseries_data()
    state.selected_range = (state.data['date'].min(), state.data['date'].max())
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)
    notify(state, "success", "Data refreshed successfully!")

# Define the page layout
page = """
# Taipy Time Series Visualization

<|layout|columns=1 1|
<|
## Controls
**Date Range:**  
<|{selected_range}|date_range|on_change=on_date_range_change|>

**Chart Type:**  
<|{chart_type}|selector|lov=Line|Scatter|Bar|on_change=on_chart_type_change|>

**Moving Average:**  
<|{show_moving_avg}|toggle|on_change=on_moving_avg_toggle|> Show Moving Average

<|{moving_avg_window}|slider|min=2|max=10|step=1|on_change=on_window_change|>
Moving Average Window: <|{moving_avg_window}|>

<|Refresh Data|button|on_action=on_refresh|>
|>

<|
## Visualization
<|{chart}|figure|>
|>
|>
"""

# Create and run the Gui
if __name__ == "__main__":
    gui = Gui(page)
    gui.run(dark_mode=False)
