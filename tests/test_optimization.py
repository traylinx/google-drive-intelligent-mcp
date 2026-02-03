import unittest
from unittest.mock import MagicMock, patch
import sys
import os

from src.client import DriveClient
from src.intelligent_client import IntelligentDriveClient

class TestOptimization(unittest.TestCase):

    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_drive_client_list_files_fields(self, mock_build, mock_get_credentials):
        # Setup mocks
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = MagicMock()
        mock_service.files.return_value = mock_files
        mock_list = MagicMock()
        mock_files.list.return_value = mock_list
        mock_list.execute.return_value = {'files': []}

        client = DriveClient()

        # Test with default fields (backward compatibility)
        client.list_files()
        # Verify default fields are used
        args, kwargs = mock_files.list.call_args
        self.assertIn('fields', kwargs)
        # We don't strictly check the exact string here as it might change, but we know it should be the long one
        self.assertTrue(len(kwargs['fields']) > 20)

        # Test with custom fields
        custom_fields = "files(id, name)"
        try:
            client.list_files(fields=custom_fields)

            args, kwargs = mock_files.list.call_args
            self.assertEqual(kwargs['fields'], custom_fields)
        except TypeError:
            self.fail("list_files does not accept 'fields' argument yet")

    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_find_and_heal_path_optimization(self, mock_build, mock_get_credentials):
        # Setup mocks
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = MagicMock()
        mock_service.files.return_value = mock_files

        client = IntelligentDriveClient()

        # Mock the service response
        mock_list_req = MagicMock()
        mock_files.list.return_value = mock_list_req
        mock_list_req.execute.return_value = {'files': [{'id': '123', 'name': 'test_folder'}]}

        # Run the method
        try:
            client.find_and_heal_path('/test_folder')
        except TypeError:
             # If list_files is called with fields but doesn't support it, it might raise TypeError
             # depending on how find_and_heal_path is implemented (if it's already updated but client isn't)
             # But here we assume we test the full flow.
             pass

        # Check calls to service.files().list
        # We expect calls to have fields="files(id, name)"

        optimized_calls = []
        for call in mock_files.list.call_args_list:
            args, kwargs = call
            if 'fields' in kwargs and kwargs['fields'] == "files(id, name)":
                optimized_calls.append(call)

        self.assertTrue(len(optimized_calls) > 0, "find_and_heal_path did not use optimized fields")

if __name__ == '__main__':
    unittest.main()
