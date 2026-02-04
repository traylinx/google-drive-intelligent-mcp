import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add repo root to path
sys.path.append(os.getcwd())

from src.client import DriveClient
from src.intelligent_client import IntelligentDriveClient

class TestOptimization(unittest.TestCase):
    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_field_masking_current_behavior(self, mock_build, mock_get_credentials):
        """
        Verifies that find_and_heal_path currently uses the full fields list.
        """
        # Setup mock service
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = mock_service.files.return_value
        # mock_files.list is the method being called with arguments we want to inspect
        mock_list_method = mock_files.list

        # The return value of list() is the request object, on which execute() is called
        mock_request = mock_list_method.return_value

        # Setup return values for list().execute() to simulate a successful path finding
        mock_request.execute.side_effect = [
            {'files': [{'id': 'folder_id_1', 'name': 'Project'}]}, # for "Project"
            {'files': [{'id': 'folder_id_2', 'name': '2026'}]},    # for "2026"
            {'files': [{'id': 'file_id_3', 'name': 'Budget'}]}     # for "Budget"
        ]

        client = IntelligentDriveClient()

        # Path to find: /Project/2026/Budget
        client.find_and_heal_path("/Project/2026/Budget")

        # Verify calls
        # We expect 3 calls to list().
        if mock_list_method.call_count > 0:
            call_args = mock_list_method.call_args_list[0]
            _, kwargs = call_args

            # Now we expect reduced fields
            expected_fields = "files(id, name)"

            print(f"DEBUG: Actual fields called: {kwargs.get('fields')}")
            self.assertEqual(kwargs.get('fields'), expected_fields)
        else:
            self.fail("mock_files.list was not called")

    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_list_files_default_behavior(self, mock_build, mock_get_credentials):
        """
        Verifies that list_files defaults to full fields if not specified.
        """
        # Setup mock service
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = mock_service.files.return_value
        mock_list_method = mock_files.list
        mock_request = mock_list_method.return_value
        mock_request.execute.return_value = {'files': []}

        client = DriveClient()
        client.list_files(query="test")

        if mock_list_method.call_count > 0:
            call_args = mock_list_method.call_args_list[0]
            _, kwargs = call_args
            expected_full_fields = "nextPageToken, files(id, name, mimeType, parents, owners, modifiedTime, webViewLink, size)"
            self.assertEqual(kwargs.get('fields'), expected_full_fields)

if __name__ == '__main__':
    unittest.main()
