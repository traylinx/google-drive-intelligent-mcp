import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Add repo root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.client import DriveClient
from src.intelligent_client import IntelligentDriveClient

class TestOptimization(unittest.TestCase):
    def setUp(self):
        self.mock_service = MagicMock()
        self.mock_files = MagicMock()
        self.mock_service.files.return_value = self.mock_files

        # Patch build to return our mock service
        # We need to patch where it is used, which is src.client.build
        self.patcher = patch('src.client.build', return_value=self.mock_service)
        self.patcher.start()

        # Patch get_credentials to avoid auth
        self.auth_patcher = patch('src.client.get_credentials')
        self.auth_patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.auth_patcher.stop()

    def test_list_files_default_fields(self):
        client = DriveClient()
        # Mock execute return
        self.mock_files.list.return_value.execute.return_value = {'files': []}

        client.list_files(query="test", limit=10)

        # Verify default fields were requested
        args, kwargs = self.mock_files.list.call_args
        self.assertIn('fields', kwargs)
        self.assertEqual(
            kwargs['fields'],
            "nextPageToken, files(id, name, mimeType, parents, owners, modifiedTime, webViewLink, size)"
        )

    def test_find_and_heal_path_optimization_check(self):
        client = IntelligentDriveClient()

        # Mock responses for the path healing

        # We simulate the scenario where exact match fails, and it falls back to listing children
        # Call 1: Exact match query -> returns empty list (fail)
        # Call 2: Children query -> returns list of files (success)

        self.mock_files.list.return_value.execute.side_effect = [
            {'files': []}, # Exact match fails
            {'files': [{'id': '1', 'name': 'Project'}]} # Fuzzy search succeeds
        ]

        client.find_and_heal_path('Project')

        # Verify calls
        calls = self.mock_files.list.call_args_list
        self.assertTrue(len(calls) >= 2, "Should have made at least 2 calls")

        # Check the fuzzy match call (should be the last one in this simple scenario)
        fuzzy_call_kwargs = calls[1][1]

        # Check that the query is indeed the fallback one
        self.assertIn("'root' in parents", fuzzy_call_kwargs.get('q', ''))

        # THIS ASSERTION CONFIRMS OPTIMIZED BEHAVIOR
        # We expect it to use the optimized fields list
        expected_fields = "files(id, name)"
        self.assertEqual(
            fuzzy_call_kwargs.get('fields'),
            expected_fields,
            "Should use optimized fields"
        )

        # Check the exact match call (the first one)
        exact_match_kwargs = calls[0][1]
        self.assertEqual(
            exact_match_kwargs.get('fields'),
            expected_fields,
            "Exact match should also use optimized fields"
        )

if __name__ == '__main__':
    unittest.main()
