# run_tests.py
import unittest
import os
import sys

# Add the parent directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Discover and run all tests
loader = unittest.TestLoader()
start_dir = os.path.join(os.path.dirname(__file__), 'tests')
suite = loader.discover(start_dir)

runner = unittest.TextTestRunner()
runner.run(suite)
