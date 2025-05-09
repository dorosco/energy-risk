import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

def dual_peak_hydrology_model(t, A, B1, B2, w, phi1, phi2):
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
    return A + B1 * np.sin(w * t/365 + phi1) + B2 * np.sin(w * t/365 + phi2)
    #return A + B1 * np.cos(w * t/365 + phi1) + B2 * np.cos(w * t/365 + phi2)

def first_sin_model(t, A, B1, B2, w, phi1, phi2):
    return A * 0.5 + B1 * np.sin(w * t/365 + phi1)

def second_sin_model(t, A, B1, B2, w, phi1, phi2):
    return A * 0.0 + B2 * np.sin(w * t/365 + phi2)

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
        np.mean(hydrology_data),  # A: Average hydrological level
        np.std(hydrology_data) / 2,  # B1: First peak amplitude
        np.std(hydrology_data) / 2,  # B2: Second peak amplitude
        2 * np.pi,  # w: One cycle per year
        np.pi / 4,  # phi1: Phase shift for first peak (around March)
        3 * np.pi / 4  # phi2: Phase shift for second peak (around September)
    ]
    
    # Perform curve fitting
    popt, pcov = curve_fit(
        dual_peak_hydrology_model, 
        time_points, 
        hydrology_data, 
        p0=initial_guess
    )
    
    return popt, pcov

def plot_dual_peak_hydrology(time_points, hydrology_data, popt):
    """
    Visualize the original data and the fitted dual-peak sinusoidal model.
    
    Parameters:
    - time_points: Array of time values
    - hydrology_data: Original hydrological measurements
    - popt: Optimal parameters from curve fitting
    """
    plt.figure(figsize=(12, 6))
    
    # Plot original data
    plt.scatter(time_points, hydrology_data, label='Actual Data', color='blue', alpha=0.7)
    
    # Plot fitted model
    model_values = dual_peak_hydrology_model(time_points, *popt)
    plt.plot(time_points, model_values, label='Fitted Model', color='red', linewidth=2)
    
    # Plot 1st sinusoid
    model_1st_sin = first_sin_model(time_points, *popt)
    plt.plot(time_points, model_1st_sin, label='1st Sin Model', color='green', linewidth=2)

    # Plot 2nd sinusoid
    model_2nd_sin = second_sin_model(time_points, *popt)
    plt.plot(time_points, model_2nd_sin, label='2nd Sin Model', color='black', linewidth=2)

    plt.title('Dual-Peak Hydrological Cycle Model')
    plt.xlabel('Time (days)')
    plt.ylabel('Spot Price')
    plt.legend()
    plt.xticks([0, 365, 730, 1095])
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.show()
    
    return popt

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
    print(x.size)
    print(len(x))
    x_norm = normalize_1d(x)*len(x)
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
    
    # Visualize the model
    plot_dual_peak_hydrology(time_points, true_hydrology, popt)


if __name__ == "__main__":
    #main()
    main_colombia()