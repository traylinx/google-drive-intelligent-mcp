import unittest
from unittest.mock import MagicMock, patch
import sys
import os

from src.client import DriveClient
from src.intelligent_client import IntelligentDriveClient

class TestDriveOptimization(unittest.TestCase):
    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_list_files_default_fields(self, mock_build, mock_get_credentials):
        # Setup mock
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = MagicMock()
        mock_service.files.return_value = mock_files
        mock_list = MagicMock()
        mock_files.list.return_value = mock_list
        mock_list.execute.return_value = {'files': []}

        # Test DriveClient.list_files
        client = DriveClient()
        client.list_files(limit=10)

        # Verify call args
        args, kwargs = mock_files.list.call_args
        self.assertIn('fields', kwargs)
        # Current behavior: hardcoded fields (default)
        expected_fields = "nextPageToken, files(id, name, mimeType, parents, owners, modifiedTime, webViewLink, size)"
        self.assertEqual(kwargs['fields'], expected_fields)

    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_list_files_custom_fields(self, mock_build, mock_get_credentials):
        # Setup mock
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = MagicMock()
        mock_service.files.return_value = mock_files
        mock_list = MagicMock()
        mock_files.list.return_value = mock_list
        mock_list.execute.return_value = {'files': []}

        # Test DriveClient.list_files with custom fields
        client = DriveClient()
        custom_fields = "files(id, name)"
        client.list_files(limit=10, fields=custom_fields)

        # Verify call args
        args, kwargs = mock_files.list.call_args
        self.assertIn('fields', kwargs)
        self.assertEqual(kwargs['fields'], custom_fields)

    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_find_and_heal_path_optimization(self, mock_build, mock_get_credentials):
        # Setup mock
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = MagicMock()
        mock_service.files.return_value = mock_files
        mock_list = MagicMock()
        mock_files.list.return_value = mock_list
        mock_list.execute.return_value = {'files': [{'id': '123', 'name': 'test'}]}

        # Test IntelligentDriveClient.find_and_heal_path
        client = IntelligentDriveClient()
        # We need to mock list_files behavior or check calls to service
        # Since find_and_heal_path calls list_files, and list_files calls service.files().list

        # Call the method
        client.find_and_heal_path("/test")

        # Verify call args
        # It might make multiple calls. We check if calls used optimized fields.

        calls = mock_files.list.call_args_list
        self.assertTrue(len(calls) > 0, "Should have made at least one API call")
        for call in calls:
            args, kwargs = call
            self.assertIn('fields', kwargs)
            # After optimization, it uses minimal fields
            expected_fields = "files(id, name)"
            self.assertEqual(kwargs['fields'], expected_fields)

if __name__ == '__main__':
    unittest.main()
