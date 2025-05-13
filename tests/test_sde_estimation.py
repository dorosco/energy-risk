import unittest
import pandas as pd
import numpy as np
import sys
import os

# Add the parent directory to path so we can import the modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from sde_estimation import *  # Import all functions from sde_estimation.py

class TestSDEEstimation(unittest.TestCase):
    """Tests for sde_estimation.py module"""
    
    def setUp(self):
        """Set up test fixtures before each test method"""
        # Create sample time series data for testing
        dates = pd.date_range(start='2023-01-01', periods=252, freq='D')
        prices = np.cumprod(1 + np.random.normal(0.0005, 0.01, 252))
        self.test_data = pd.DataFrame({
            'date': dates,
            'price': prices,
            'log_price': np.log(prices)
        })
        self.test_data['returns'] = self.test_data['price'].pct_change().fillna(0)
        self.test_data['log_returns'] = self.test_data['log_price'].diff().fillna(0)
    
    def test_calculate_returns(self):
        """Test return calculation function"""
        # Assuming your sde_estimation.py has a calculate_returns function
        result = calculate_returns(self.test_data['price'])
        
        expected = self.test_data['price'].pct_change().fillna(0)
        # Use pandas testing functionality for Series comparison
        pd.testing.assert_series_equal(result, expected)
    
    def test_estimate_drift(self):
        """Test drift estimation function"""
        # Assuming your sde_estimation.py has an estimate_drift function
        result = estimate_drift(self.test_data['returns'])
        
        # Check that result is a reasonable drift estimate (type and magnitude)
        self.assertIsInstance(result, float)
        self.assertTrue(-0.5 < result < 0.5)  # Reasonable range for daily drift
    
    def test_estimate_volatility(self):
        """Test volatility estimation function"""
        # Assuming your sde_estimation.py has an estimate_volatility function
        result = estimate_volatility(self.test_data['returns'])
        
        # Check that result is a reasonable volatility estimate
        self.assertIsInstance(result, float)
        self.assertTrue(0 < result < 0.5)  # Reasonable range for daily volatility
    
    def test_fit_geometric_brownian_motion(self):
        """Test GBM fitting function"""
        # Assuming your sde_estimation.py has a fit_gbm function
        params = fit_geometric_brownian_motion(self.test_data['price'])
        
        # Check that parameters are returned and reasonable
        self.assertIn('drift', params)
        self.assertIn('volatility', params)
        self.assertTrue(-0.5 < params['drift'] < 0.5)
        self.assertTrue(0 < params['volatility'] < 0.5)


# Add more test methods as needed for other SDE estimation functions

if __name__ == '__main__':
    unittest.main()
