import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Ensure src is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.client import DriveClient
from src.intelligent_client import IntelligentDriveClient

class TestDriveClients(unittest.TestCase):
    def setUp(self):
        # Mock credentials to avoid real auth
        self.patcher = patch('src.client.get_credentials')
        self.mock_get_creds = self.patcher.start()

        # Mock the build function
        self.build_patcher = patch('src.client.build')
        self.mock_build = self.build_patcher.start()

        # Setup mock service
        self.mock_service = MagicMock()
        self.mock_build.return_value = self.mock_service
        self.mock_files = self.mock_service.files.return_value
        self.mock_list = self.mock_files.list

    def tearDown(self):
        self.patcher.stop()
        self.build_patcher.stop()

    def test_list_files_default_fields(self):
        client = DriveClient()
        # Mock execute result
        self.mock_list.return_value.execute.return_value = {'files': []}

        client.list_files(query="test")

        # Verify default fields are used
        args, kwargs = self.mock_list.call_args
        self.assertIn('fields', kwargs)
        # Default should include mimeType but NOT nextPageToken
        self.assertNotIn('nextPageToken', kwargs['fields'])
        self.assertIn('mimeType', kwargs['fields'])

    def test_find_and_heal_path_calls(self):
        client = IntelligentDriveClient()

        # Setup mock responses for list_files
        # Scenario: Resolve path "Folder/File"
        # 1. list_files(name='Folder' and 'root' in parents) -> returns [{'id': 'folder_id', 'name': 'Folder'}]
        # 2. list_files(name='File' and 'folder_id' in parents) -> returns [{'id': 'file_id', 'name': 'File'}]

        self.mock_list.return_value.execute.side_effect = [
            {'files': [{'id': 'folder_id', 'name': 'Folder', 'mimeType': 'folder'}]},
            {'files': [{'id': 'file_id', 'name': 'File', 'mimeType': 'file'}]}
        ]

        result = client.find_and_heal_path("Folder/File")

        self.assertEqual(result, 'file_id')

        # Check calls
        self.assertEqual(self.mock_list.call_count, 2)

        # Check fields in calls
        # Should request minimal fields
        call_args_list = self.mock_list.call_args_list
        for call in call_args_list:
            _, kwargs = call
            self.assertEqual(kwargs['fields'], 'files(id, name)')

if __name__ == '__main__':
    unittest.main()
