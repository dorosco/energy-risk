import pandas as pd
import numpy as np
from scipy.optimize import curve_fit

def dual_peak_hydrology_model(t, A, B1, B2, phi1, phi2):
    """
    Sinusoidal model for hydrological cycles with two distinct rainy periods.
    
    Parameters:
    - t: Time (typically months or days)
    - A: Base/average hydrological level
    - B1: Amplitude of first rainy period
    - B2: Amplitude of second rainy period
    - w: Angular frequency (cycles per year)
    - phi1: Phase shift for first rainy period
    - phi2: Phase shift for second rainy period
    
    Model: A + B1 * sin(w * t + phi1) + B2 * sin(w * t + phi2)
    """
    return A + B1 * np.cos(2 * np.pi / 365 * (t + phi1)) + B2 * np.cos(2 * np.pi / 365 * (t + phi2))


def simple_peak_hydrology_model(t, A, B, phi):
    return A + B * np.cos(2 * np.pi / 365 * (t + phi))

def first_sin_model(t, A, B1, B2, phi1, phi2):
    """
    Function used for visualization purpose in the case of
    the dual peak model
    """
    return A * 0.5 + B1 * np.cos(2 * np.pi / 365 * (t + phi1))

def second_sin_model(t, A, B1, B2, phi1, phi2):
    """
    Function used for visualization purpose in the case of
    the dual peak model
    """
    return A * 0.0 + B2 * np.cos(2 * np.pi / 365 * (t + phi2))

def fit_dual_peak_hydrology(time_points, hydrology_data):
    """
    Fit a dual-peak sinusoidal model to hydrological data.
    
    Parameters:
    - time_points: Array of time values
    - hydrology_data: Corresponding array of hydrological measurements
    
    Returns:
    - Optimal parameters (A, B1, B2, w, phi1, phi2)
    - Covariance matrix of the parameters
    """
    # Initial guess for parameters
    initial_guess = [
        100,  # A: Average hydrological level
        1,  # B1: First peak amplitude
        1,  # B2: Second peak amplitude
        1,  # phi1: Phase shift for first peak (around March)
        1  # phi2: Phase shift for second peak (around September)
    ]
    
    lower_bound = [100, 0, 0, -np.inf, -np.inf]
    upper_bound = [+np.inf, +np.inf, +np.inf, +np.inf, +np.inf]
    bounds_param = (
        lower_bound,
        upper_bound
    )

    # Perform curve fitting
    popt, pcov = curve_fit(
        dual_peak_hydrology_model, 
        time_points, 
        hydrology_data, 
        p0=initial_guess,
        bounds = bounds_param
    )
    
    return popt, pcov

def fit_simple_peak_hydrology(time_points, hydrology_data):
    initial_guess = [
        200, # A
        1, # B
        1  # phi
    ]

    lower_bound = [100, 0, -np.inf]
    upper_bound = [+np.inf, +np.inf, +np.inf]
    bounds_param = (
        lower_bound,
        upper_bound
    )

    popt, pcov = curve_fit(
        simple_peak_hydrology_model, 
        time_points, 
        hydrology_data, 
        p0=initial_guess,
        bounds = bounds_param
    )
    
    return popt, pcov


# Example usage

def normalize_1d(data):
    y = (data - data.min()) / (data.max()-data.min())
    return y

def main_colombia():
    # Simulated monthly hydrological data with two rainy periods
    
    spotprice_leido = pd.read_csv("ts_spotprice.csv", usecols=[1,2])
    m_result = spotprice_leido
    m_result['fecha'] = pd.to_datetime(m_result['fecha'])
    x = np.array(m_result["fecha"].apply(pd.Timestamp.timestamp).to_list())
    x_norm = normalize_1d(x)*8947
    y = np.array(spotprice_leido["valor"])


    #np.random.seed(42)
    #time_points = np.linspace(0, 24, 25)  # 25 months
    time_points = x_norm  # 8947 days

    # Simulate data with two peaks (e.g., March and September)
    true_hydrology = y
    
    # Fit the model
    popt, pcov = fit_dual_peak_hydrology(time_points, true_hydrology)
    
    # Print optimal parameters
    A, B1, B2, w, phi1, phi2 = popt
    print("Model Parameters COLOMBIA:")
    print(f"Base Level (A): {A:.2f}")
    print(f"First Peak Amplitude (B1): {B1:.2f}")
    print(f"Second Peak Amplitude (B2): {B2:.2f}")
    print(f"Angular Frequency (w): {w:.4f}")
    print(f"First Peak Phase Shift (phi1): {phi1:.2f}")
    print(f"Second Peak Phase Shift (phi2): {phi2:.2f}")
    
    # First peak day calculation
    first_peak_day = (phi1 * 365 / (2 * np.pi)) % 365
    second_peak_day = (phi2 * 365 / (2 * np.pi)) % 365
    print(f"\nFirst Peak Day: {first_peak_day:.1f}")
    print(f"Second Peak Day: {second_peak_day:.1f}")
    

if __name__ == "__main__":
    #main()
    main_colombia()