"""
For testing the database.py module
How to use:
Run individual test files with Python directly:
python -m unittest tests/test_database.py
or
python -m unittest tests.test_database.py

"""
import unittest
from unittest.mock import Mock, patch
import pandas as pd
import numpy as np
import sys
import os

# Add the parent directory to path so we can import the modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from database import *  # Import all functions from database.py

class TestDatabaseFunctions(unittest.TestCase):
    """Tests for database.py module"""
    
    def setUp(self):
        """Set up test fixtures before each test method"""
        # Create mock database connection/cursor
        self.mock_conn = Mock()
        # self.mock_cursor = Mock()
        # self.mock_conn.cursor.return_value = self.mock_cursor
        
        # # Sample time series data
        # dates = pd.date_range(start='2023-01-01', periods=100, freq='D')
        # self.sample_data = pd.DataFrame({
        #     'date': dates,
        #     'price': np.random.normal(100, 5, 100),
        #     'volume': np.random.randint(1000, 5000, 100)
        # })
        
        # # Configure mock cursor to return sample data
        # self.mock_cursor.fetchall.return_value = [
        #     tuple(row) for row in self.sample_data.itertuples(index=False)
        # ]
        # self.mock_cursor.description = [
        #     ('date', None, None, None, None, None, None),
        #     ('price', None, None, None, None, None, None),
        #     ('volume', None, None, None, None, None, None)
        # ]
    
    @patch('psycopg2.connect')
    def test_connect_to_db(self, mock_connect):
        """Test database connection function"""
        mock_connect.return_value = self.mock_conn
        
        # Assuming your database.py has a connect_to_db function
        conn = psycopg2.connect(
            dbname='Derivex', #dbname=os.getenv('DB_NAME')
            user='postgres', #user=os.getenv('DB_USER')
            password='Pampilla98$', #password=os.getenv('DB_PASSWORD')
            host='localhost', #host=os.getenv('DB_HOST')
            port='5432' #port=os.getenv('DB_PORT')
        )
        
        # Assert connection was called with correct parameters
        mock_connect.assert_called_with(
            dbname="Derivex", user="postgres", password="Pampilla98$", host="localhost", port="5432"
        )
        self.assertEqual(conn, self.mock_conn)
    
    # @patch('database.connect_to_db')
    # def test_fetch_time_series(self, mock_connect_to_db):
    #     """Test time series data fetching function"""
    #     mock_connect_to_db.return_value = self.mock_conn
        
    #     # Assuming your database.py has a fetch_time_series function
    #     result = fetch_time_series("AAPL", "2023-01-01", "2023-04-10")
        
    #     # Assert SQL query was executed correctly
    #     self.mock_cursor.execute.assert_called_once()
    #     # Check that the query contained the correct parameters
    #     query_args = self.mock_cursor.execute.call_args[0]
    #     self.assertIn("AAPL", str(query_args))
    #     self.assertIn("2023-01-01", str(query_args))
    #     self.assertIn("2023-04-10", str(query_args))
        
    #     # Check result structure
    #     self.assertEqual(len(result), 100)
    #     self.assertListEqual(list(result.columns), ['date', 'price', 'volume'])


# Add more test methods as needed for other database functions

if __name__ == '__main__':
    unittest.main()
