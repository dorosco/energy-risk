import unittest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
import numpy as np
import sys
import os

# Add the parent directory to path so we can import the modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import main  # Import the main module
from database import *
from sde_estimation import *

class TestMainFunctions(unittest.TestCase):
    """Tests for main.py module"""
    
    def setUp(self):
        """Set up test fixtures before each test method"""
        # Create sample data that would be returned by the database module
        dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
        self.sample_data = pd.DataFrame({
            'date': dates,
            'price': np.random.normal(100, 5, 100),
            'volume': np.random.randint(1000, 5000, 100)
        })
    
    @patch('database.fetch_time_series')
    @patch('sde_estimation.fit_geometric_brownian_motion')
    def test_main_workflow(self, mock_fit_gbm, mock_fetch_data):
        """Test main workflow that integrates both modules"""
        # Configure mocks
        mock_fetch_data.return_value = self.sample_data
        mock_fit_gbm.return_value = {'drift': 0.001, 'volatility': 0.02}
        
        # Assuming your main.py has a run_analysis function
        result = main.run_analysis("AAPL", "2023-01-01", "2023-04-10")
        
        # Assert both mocked functions were called
        mock_fetch_data.assert_called_once_with("AAPL", "2023-01-01", "2023-04-10")
        mock_fit_gbm.assert_called_once()
        
        # Assert the result contains expected keys
        self.assertIn('parameters', result)
        self.assertIn('drift', result['parameters'])
        self.assertIn('volatility', result['parameters'])
    
    @patch('taipy.Core')
    @patch('taipy.Gui')
    def test_taipy_integration(self, mock_gui, mock_core):
        """Test Taipy integration"""
        # Assuming your main.py has a run_interactive_dashboard function
        main.run_interactive_dashboard()
        
        # Assert that Taipy was correctly initialized
        mock_core.assert_called_once()
        mock_gui.assert_called_once()

# Add more test methods as needed for other main functions

if __name__ == '__main__':
    unittest.main()
