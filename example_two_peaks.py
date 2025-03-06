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
    return A + B1 * np.sin(w * t + phi1) + B2 * np.sin(w * t + phi2)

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
    
    plt.title('Dual-Peak Hydrological Cycle Model')
    plt.xlabel('Time (months)')
    plt.ylabel('Hydrological Measurement')
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.show()
    
    return popt

# Example usage
def main():
    # Simulated monthly hydrological data with two rainy periods
    np.random.seed(42)
    time_points = np.linspace(0, 24, 25)  # 25 months
    
    # Simulate data with two peaks (e.g., March and September)
    true_hydrology = (
        100 +  # Base level
        20 * np.sin(2 * np.pi * time_points / 12 + np.pi/4) +  # First peak
        15 * np.sin(2 * np.pi * time_points / 12 + 3*np.pi/4) +  # Second peak
        np.random.normal(0, 5, 25)  # Add some noise
    )
    
    # Fit the model
    popt, pcov = fit_dual_peak_hydrology(time_points, true_hydrology)
    
    # Print optimal parameters
    A, B1, B2, w, phi1, phi2 = popt
    print("Model Parameters:")
    print(f"Base Level (A): {A:.2f}")
    print(f"First Peak Amplitude (B1): {B1:.2f}")
    print(f"Second Peak Amplitude (B2): {B2:.2f}")
    print(f"Angular Frequency (w): {w:.4f}")
    print(f"First Peak Phase Shift (phi1): {phi1:.2f}")
    print(f"Second Peak Phase Shift (phi2): {phi2:.2f}")
    
    # First peak month calculation
    first_peak_month = (phi1 * 12 / (2 * np.pi)) % 12
    second_peak_month = (phi2 * 12 / (2 * np.pi)) % 12
    print(f"\nFirst Peak Month: {first_peak_month:.1f}")
    print(f"Second Peak Month: {second_peak_month:.1f}")
    
    # Visualize the model
    plot_dual_peak_hydrology(time_points, true_hydrology, popt)

if __name__ == "__main__":
    main()