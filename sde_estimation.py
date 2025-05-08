import sdepy
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import linregress
from scipy.stats import norm 
from scipy.optimize import minimize
from sdepy import SDE, integrator, kfunc


## Electricity Price Model Lucia and Schwartz (2000)
## LOG LEVEL MODEL
# The model is a mean-reverting process with a seasonal component.
# The SDE is given by:
# dPt = kappa * (b(t) - ln(Pt)) * Pt + sigma * Pt * dWt
# b(t) = 1/kappa * (0.5 * sigma^2 + f'(t)) + f(t)
class EPM_Lucia_Schwartz_Log(SDE, integrator):
            
    def sde(self, t, x,
            kappa=np.float64(2.5),
            sigma=np.float64(1.5),
            alpha_base=np.float64(158.5),
            seasonal_amp=np.float64(30.0),
            Tao=np.float64(45/365)
        ):
        """Define the SDE for the model"""
        # Deterministic seasonal component of drift
        self.kappa = np.float64(kappa)
        self.sigma = np.float64(sigma)
        self.f_t = np.float64(alpha_base) + np.float64(seasonal_amp) * np.cos(2.0 * np.pi * (t - Tao))
        # First derivative of the seasonal component
        self.f_t_prime = -2.0 * np.pi * np.float64(seasonal_amp) * np.sin(2.0 * np.pi * (t - Tao))
        # deterministic seasonal function a(t), equation (5) of paper
        self.b_t = 1.0 / np.float64(kappa) * (0.5 * self.sigma ** 2 + self.f_t_prime) + self.f_t
        # Mean reversion drift term, equation (4) of paper
        # kappa is the mean reversion speed
        self.drift = np.float64(kappa) * (np.float64(self.b_t) - np.log(x)) * x        
        # Constant volatility diffusion term, equation (4) of paper
        # sigma is the volatility parameter
        self.diffusion = sigma * x
        # Jump component is handled separately
        return {'dt': self.drift, 'dw': self.diffusion}
    

## Price Level Model
# dPt = kappa * (a(t) - Pt) * dt + sigma * dWt
# a(t) = 1/kappa * f'(t) + f(t)
class EPM_Lucia_Schwartz_Level(SDE, integrator):
            
    def sde(self, t, x,
            kappa=np.float64(2.5),
            sigma=np.float64(1.5),
            alpha_base=np.float64(158.5),
            seasonal_amp=np.float64(30.0),
            Tao=np.float64(45/365)
        ):
        """Define the SDE for the model"""
        # Deterministic seasonal component of drift
        self.kappa = np.float64(kappa)
        self.sigma = np.float64(sigma)
        self.f_t = np.float64(alpha_base) + np.float64(seasonal_amp) * np.cos(2.0 * np.pi * (t - Tao))
        # First derivative of the seasonal component
        self.f_t_prime = -2.0 * np.pi * np.float64(seasonal_amp) * np.sin(2.0 * np.pi * (t - Tao))
        # deterministic seasonal function a(t), equation (5) of paper
        self.a_t = 1.0 / np.float64(kappa) * self.f_t_prime + self.f_t
        # Mean reversion drift term, equation (4) of paper
        # kappa is the mean reversion speed
        self.drift = np.float64(kappa) * (np.float64(self.a_t) - np.float64(x))        
        # Constant volatility diffusion term, equation (4) of paper
        # sigma is the volatility parameter
        self.diffusion = sigma
        # Jump component is handled separately
        return {'dt': self.drift, 'dw': self.diffusion}




# Parameter Estimation Class for Lucia & Schwartz Electricity Price Model
# This class estimates the parameters of the electricity price model
class EPM_Lucia_Schwartz_Estimator:
    """
    Class for estimating parameters of the electricity price model from historical data.
    """
    def __init__(self, time_series, timestamps=None, dt=1/365):
        """
        Initialize the estimator with electricity price data.
        
        Parameters:
        - time_series: Array of electricity spot prices
        - timestamps: Corresponding timestamps (if None, will use indices)
        - dt: Time step between observations
        """
        # Store the original price data
        self.prices = np.array(time_series)
        
        # Take logarithm of prices
        self.log_prices = np.log(self.prices)
        
        # Set timestamps [section actually not used,  maintained only for reference]
        if timestamps is None:
            self.timestamps = np.arange(len(time_series)) * dt
        else:
            self.timestamps = np.array(timestamps)
        
        self.dt = dt
        self.n = len(time_series)

        # Set timeline for estimation
        self.t0 = 0 # initial time
        self.T = (len(time_series) - 1) * dt # final time (years)
        self.timeline = np.linspace(self.t0, self.T, int((self.T-self.t0)/dt)+1)   # Time grid
        
        # Results storage
        self.params = None
        self.filtered_series = None
        self.jumps = None
    
    def detect_jumps(self, threshold=3.0):
        """
        Detect jumps in the time series using a moving window and threshold.
        Returns indices of detected jumps.
        
        Parameters:
        - threshold: Number of standard deviations to use as threshold
        """
        # Calculate returns
        returns = np.diff(self.log_prices)
        
        # Compute rolling mean and std using forward-looking window
        window_size = min(20, len(returns) // 4)  # Use 20 days or 1/4 of data
        rolling_mean = np.zeros_like(returns)
        rolling_std = np.zeros_like(returns) + 1.0
        
        # Simple implementation of rolling statistics
        for i in range(len(returns)):
            window_start = max(0, i - window_size)
            window_end = min(i, len(returns))
            if i > 0:
                window_data = returns[window_start:window_end]
            else:
                window_data = returns[0:19] # to avoid error by empty window
            
            # Exclude extreme values when computing stats to avoid bias
            window_data_filtered = window_data[
                np.abs(window_data - np.median(window_data)) < 3 * np.std(window_data)
            ]
            
            if len(window_data_filtered) > 0:
                rolling_mean[i] = np.mean(window_data_filtered)
                if np.std(window_data_filtered) != 0:
                    rolling_std[i] = np.std(window_data_filtered)
            else:
                rolling_mean[i] = np.mean(window_data)
                if np.std(window_data) != 0:
                    rolling_std[i] = np.std(window_data)
        
        # Identify returns that exceed the threshold
        z_scores = (returns - rolling_mean) / rolling_std
        jump_indices = np.where(np.abs(z_scores) > threshold)[0]
        
        # Convert to original time series indices
        jump_indices = jump_indices + 1  # +1 because returns are diff
        
        # Identify jump sizes
        jump_sizes = np.zeros(len(self.log_prices))
        jump_sizes[jump_indices] = returns[jump_indices - 1] - rolling_mean[jump_indices - 1]
        
        return jump_indices, jump_sizes
    
    def estimate_seasonal_component(self):
        """
        Estimate seasonal component from the time series.
        """
        
        # Fit sinusoidal function for yearly seasonality
        def seasonal_func(t, alpha_base, seasonal_amp, Tao):
            return alpha_base + seasonal_amp * np.cos(2.0 * np.pi * (t - Tao))
        
        # Prepare data by removing outliers and smoothing
        smoothed_data = pd.Series(self.log_prices).rolling(window=30, center=True).mean().dropna()
        
        # Ensure the lengths of timeline and smoothed_data match
        min_length = min(len(smoothed_data), len(self.timeline))
        adjusted_timeline = self.timeline[:min_length]

        # Define error function for optimization
        def seasonal_error(params):
            alpha_base, seasonal_amp, Tao = params
            predicted = seasonal_func(adjusted_timeline, alpha_base, seasonal_amp, Tao)
            error = smoothed_data - predicted
            return np.sum(error ** 2)

        # Initial guess for the parameters
        initial_guess = [1.0, 1.0, 1.0]
        bounds = [(None, None), (0.01, None), (None, None)]  # Bounds for the parameters
        # Optimize the parameters
        result = minimize(seasonal_error,
                    initial_guess,
                    bounds=bounds,
                    method='L-BFGS-B')
        # Extract the optimized parameters
        alpha_base_opt, seasonal_amp_opt, Tao_opt = result.x

        # Return fitted seasonal component
        if result.success:
            print("Optimization successful.")
            print(f"Optimized parameters: {result.x}")
        else:
            print("Optimization failed.")
            print(f"Error message: {result.message}")
            print(f"Error code: {result.status}")
            print(f"Final error: {result.fun}")
            print(f"Final parameters: {result.x}")
            print(f"Initial guess: {initial_guess}")
            print(f"Bounds: {bounds}")
            print(f"Number of iterations: {result.nit}")
    
        seasonal = seasonal_amp_opt * np.cos(2.0 * np.pi * (self.timeline - Tao_opt))
        return seasonal, alpha_base_opt, seasonal_amp_opt, Tao_opt
    
    def fit(self, remove_jumps=True):
        """
        Fit the model parameters to the time series data.
        
        Parameters:
        - remove_jumps: Whether to remove detected jumps before parameter estimation
        
        Returns:
        - Dictionary of estimated parameters
        """
        # Step 1: Detect jumps
        jump_indices, jump_sizes = self.detect_jumps()
        self.jumps = np.zeros_like(self.log_prices)
        self.jumps[jump_indices] = jump_sizes[jump_indices]
        
        # Remove jumps from the series if requested
        filtered_series = self.log_prices.copy()
        if remove_jumps:
            # Subtract jump components
            for idx in jump_indices:
                filtered_series[idx] -= jump_sizes[idx]
        
        self.filtered_series = filtered_series
        
        # Step 2: Estimate seasonal component
        seasonal, alpha_base_opt, seasonal_amp_opt, Tao_opt = self.estimate_seasonal_component()

        # De-seasonalize the series
        deseasonalized = filtered_series - (seasonal + alpha_base_opt)
        
        # Step 3: Estimate mean reversion parameters using regression
        X = deseasonalized[:-1]
        y = np.diff(deseasonalized)
        dt = 1/365  # Assuming daily data
        
        # Performs regression: dX = kappa(mu - X)dt
        # y = intercept + slope * X
        # where intercept = kappa * mu * dt and slope = - kappa * dt
        res = linregress(X, y)

        # Calculate kappa and mu from the regression results
        kappa = -res.slope / dt
        mu = res.intercept / (kappa * dt)
        residuals = y - kappa * (mu - X) * dt
        # Calculate the standard deviation of the residuals
        # This is the estimated volatility
        # We assume that the residuals are normally distributed
        # and that the standard deviation is constant over time
        sigma = np.std(residuals) / np.sqrt(dt)
        
        # Step 4: Return the estimated parameters        
        self.params = {
            'kappa': kappa,
            'mu': mu,
            'sigma': sigma,
            'alpha_base': alpha_base_opt,
            'seasonal_amp': seasonal_amp_opt,
            'Tao': Tao_opt*365, # Convert to days
            'seasonal': seasonal # Seasonal component
        }
        
        return self.params
    
    
    def simulate_from_fitted_params(self,
            n_paths=10,
            forecast_days=None,
            initial_date=None, # value in days from the start of the year
            initial_price=None):
        """
        Simulate paths using the fitted parameters.
        
        Parameters:
        - n_paths: Number of simulation paths
        - forecast_days: Number of days to forecast (default: same as historical data)
        
        Returns:
        - Simulated paths
        """
        if self.params is None:
            raise ValueError("Model must be fitted first. Call fit() method.")
        
        # Create time grid for simulation
        if forecast_days is None:
            forecast_days = self.timestamps[-1] - self.timestamps[0]

        day_init = initial_date
        day_final = day_init + forecast_days
        sim_t = np.linspace(day_init/365, day_final/365, int(forecast_days/self.dt) + 1) # time grid for simulation

        # If initial price is not provided, use the last observed price
        if initial_price is None:
            initial_price = self.prices[-1]

        # Simulate paths 
        # using the fitted parameters
        price_paths = EPM_Lucia_Schwartz_Log(
            x0=initial_price,
            kappa=self.params['kappa'],
            sigma=self.params['sigma'],
            alpha_base=self.params['alpha_base'],
            seasonal_amp=self.params['seasonal_amp'],
            Tao=self.params['Tao']/365,
            paths=n_paths)(sim_t)
        
        return sim_t, price_paths