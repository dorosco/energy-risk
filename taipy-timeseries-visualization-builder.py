import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import taipy as tp
from taipy.gui import Gui, notify
from taipy.gui.builder import page, part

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

# Callbacks for UI interactions
def on_date_range_change(state):
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)

def on_chart_type_change(state):
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)

def on_moving_avg_toggle(state):
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)

def on_window_change(state):
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)

def on_refresh(state):
    state.data = generate_timeseries_data()
    state.selected_range = (state.data['date'].min(), state.data['date'].max())
    state.chart = create_chart(state.data, state.selected_range, state.chart_type, 
                              state.show_moving_avg, state.moving_avg_window)
    notify(state, "success", "Data refreshed successfully!")

# Define the controls part using the builder
@part
def controls_part(state):
    with part.elem("div", class_name="controls-container"):
        part.title("Controls", level=2)
        
        with part.elem("div", class_name="control-group"):
            part.text("Date Range:", class_name="control-label")
            part.date_range(value="{selected_range}", on_change=on_date_range_change)
        
        with part.elem("div", class_name="control-group"):
            part.text("Chart Type:", class_name="control-label")
            part.selector(value="{chart_type}", 
                          lov=["Line", "Scatter", "Bar"], 
                          on_change=on_chart_type_change)
        
        with part.elem("div", class_name="control-group"):
            part.text("Moving Average:", class_name="control-label")
            part.toggle(value="{show_moving_avg}", 
                       on_change=on_moving_avg_toggle, 
                       label="Show Moving Average")
        
        with part.elem("div", class_name="control-group"):
            part.slider(value="{moving_avg_window}", 
                      min=2, max=10, step=1, 
                      on_change=on_window_change)
            with part.elem("div", class_name="slider-value"):
                part.text("Moving Average Window: ")
                part.text("{moving_avg_window}")
        
        with part.elem("div", class_name="button-container"):
            part.button("Refresh Data", on_action=on_refresh)

# Define the visualization part using the builder
@part
def visualization_part(state):
    with part.elem("div", class_name="visualization-container"):
        part.title("Visualization", level=2)
        part.figure("{chart}", height="500px")

# Create the main page with the builder
@page
def main_page(state):
    part.title("Taipy Time Series Visualization", level=1)
    
    # Create a two-column layout
    with part.elem("div", class_name="main-container"):
        with part.elem("div", class_name="column"):
            controls_part(state)
        
        with part.elem("div", class_name="column"):
            visualization_part(state)

# CSS styles
css = """
.main-container {
    display: flex;
    gap: 20px;
}

.column {
    flex: 1;
    background-color: #f8f9fa;
    padding: 15px;
    border-radius: 8px;
}

.controls-container, .visualization-container {
    width: 100%;
}

.control-group {
    margin-bottom: 15px;
}

.control-label {
    font-weight: bold;
    margin-bottom: 5px;
}

.slider-value {
    margin-top: 5px;
}

.button-container {
    margin-top: 20px;
}

h1 {
    color: #2c3e50;
    font-family: Arial, sans-serif;
}

h2 {
    color: #2c3e50;
    font-family: Arial, sans-serif;
    margin-bottom: 15px;
}
"""

# Stylekit for Taipy controls
stylekit = {
    "button": {
        "border_radius": "4px",
        "background": "#3498db",
        "color": "white",
        "padding": "8px 16px",
        "font_weight": "bold"
    },
    "toggle": {
        "background": "#3498db",
        "border_radius": "15px"
    },
    "slider": {
        "color": "#3498db"
    }
}

# Create and run the GUI
if __name__ == "__main__":
    # Initialize with data
    initial_state = {
        "data": data,
        "selected_range": selected_range,
        "chart_type": chart_type,
        "show_moving_avg": show_moving_avg,
        "moving_avg_window": moving_avg_window,
        "chart": chart
    }
    
    # Create GUI with the builder page
    gui = Gui(pages={"": main_page})
    
    # Run the GUI with custom styles
    gui.run(stylekit=stylekit, css=css, state=initial_state, dark_mode=False)
