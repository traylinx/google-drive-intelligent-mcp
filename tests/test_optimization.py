import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Assuming running from root
from src.intelligent_client import IntelligentDriveClient

class TestOptimization(unittest.TestCase):
    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_find_and_heal_path_fields(self, mock_build, mock_get_credentials):
        # Setup mock service
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = mock_service.files.return_value
        mock_list = mock_files.list

        # Setup mock responses
        mock_list_return_1 = MagicMock()
        mock_list_return_1.execute.return_value = {'files': []}

        mock_list_return_2 = MagicMock()
        mock_list_return_2.execute.return_value = {
            'files': [
                {'id': 'proj_id', 'name': 'Project', 'mimeType': 'folder', 'parents': ['root']}
            ]
        }

        mock_list.side_effect = [mock_list_return_1, mock_list_return_2]

        client = IntelligentDriveClient()

        # Call the method
        result = client.find_and_heal_path('Project')

        self.assertEqual(result, 'proj_id')

        # Verify calls
        # We expect 2 calls to list()
        self.assertEqual(mock_list.call_count, 2)

        # Check arguments of the second call (healing scan)
        args, kwargs = mock_list.call_args_list[1]

        print(f"Call 2 fields: {kwargs.get('fields')}")

        # Optimized behavior: Minimal fields
        expected_fields = "files(id, name)"
        self.assertEqual(kwargs.get('fields'), expected_fields)

if __name__ == '__main__':
    unittest.main()
