import sys
import unittest
from unittest.mock import MagicMock, patch
import os

# Add src to path so we can import modules from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.intelligent_client import IntelligentDriveClient

class TestPathHealingOptimization(unittest.TestCase):
    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_find_and_heal_path_fields_optimization(self, mock_build, mock_get_credentials):
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = MagicMock()
        mock_service.files.return_value = mock_files
        mock_list = MagicMock()
        mock_files.list.return_value = mock_list

        # Mock responses
        # We look for "MyFolder"
        # 1. Exact match check: q="name = 'MyFolder' and 'root' in parents" -> returns []
        # 2. List children check: q="'root' in parents" -> returns [{'name': 'MyFolder', 'id': '123'}]

        mock_list.execute.side_effect = [
            {'files': []},
            {'files': [{'id': '123', 'name': 'MyFolder'}]}
        ]

        client = IntelligentDriveClient()
        # Clear cache just in case
        client._cached_list_files.cache_clear()

        try:
            client.find_and_heal_path("MyFolder")
        except Exception as e:
            print(f"Error during execution: {e}")

        # Analyze the calls
        calls = mock_files.list.call_args_list

        found_unoptimized = False
        for i, call in enumerate(calls):
            args, kwargs = call
            q = kwargs.get('q', '')
            fields = kwargs.get('fields', '')

            # Identify the 'List children' call (Active Healing)
            if "'root' in parents" in q and "name =" not in q:
                if "owners" in fields:
                    found_unoptimized = True

        self.assertFalse(found_unoptimized, "The API call should be optimized and not request 'owners'")
        self.assertIn("files(id, name)", calls[1][1]['fields'], "The API call should use restricted fields")

if __name__ == '__main__':
    unittest.main()
