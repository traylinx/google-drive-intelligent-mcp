import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Assuming running from root
from src.client import DriveClient

class TestClientDefaults(unittest.TestCase):
    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_list_files_default_fields(self, mock_build, mock_get_credentials):
        # Setup mock service
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_files = mock_service.files.return_value
        mock_list = mock_files.list

        mock_list_return = MagicMock()
        mock_list_return.execute.return_value = {'files': []}
        mock_list.return_value = mock_list_return

        client = DriveClient()

        # Call list_files without fields argument
        client.list_files(query="test")

        # Verify call arguments
        args, kwargs = mock_list.call_args

        print(f"Call fields: {kwargs.get('fields')}")

        # Should be the full default list
        expected_full_fields = "nextPageToken, files(id, name, mimeType, parents, owners, modifiedTime, webViewLink, size)"
        self.assertEqual(kwargs.get('fields'), expected_full_fields)

if __name__ == '__main__':
    unittest.main()
