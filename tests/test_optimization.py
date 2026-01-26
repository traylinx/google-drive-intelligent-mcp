import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.intelligent_client import IntelligentDriveClient

class TestOptimization(unittest.TestCase):
    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_find_and_heal_path_fields(self, mock_build, mock_get_credentials):
        # Setup mock service
        mock_service = MagicMock()
        mock_files = MagicMock()
        mock_list = MagicMock()

        mock_build.return_value = mock_service
        mock_service.files.return_value = mock_files
        mock_files.list.return_value = mock_list

        # We need to simulate multiple calls.
        # Call 1: Exact match -> returns empty (Not Found)
        # Call 2: Fuzzy match (children) -> returns list

        # Create separate mocks for the execution results
        mock_execute_1 = MagicMock()
        mock_execute_1.get.return_value = [] # No exact match

        mock_execute_2 = MagicMock()
        mock_execute_2.get.return_value = [{'id': '123', 'name': 'TestFile'}] # Fuzzy match found

        # Configure side_effect for execute()
        # When list() is called, it returns an object with execute().
        # We need to handle that list() returns different objects or the same object that returns different values on execute().

        # Strategy: list() returns a mock. that mock's execute() has side_effect.
        mock_request = MagicMock()
        mock_files.list.return_value = mock_request
        mock_request.execute.side_effect = [
            {'files': []}, # First call result (Exact match failed)
            {'files': [{'id': '123', 'name': 'TestFile'}]} # Second call result (Children fetched)
        ]

        client = IntelligentDriveClient()
        client.find_and_heal_path('/TestFile')

        # Check calls
        print("\n--- Mock Call Inspection ---")
        calls = mock_files.list.call_args_list
        for i, call in enumerate(calls):
            kwargs = call.kwargs
            fields = kwargs.get('fields')
            limit = kwargs.get('pageSize')
            print(f"Call {i+1}: fields='{fields}', limit={limit}")

        print("----------------------------\n")

if __name__ == '__main__':
    unittest.main()
