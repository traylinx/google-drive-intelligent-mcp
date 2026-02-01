import unittest
from unittest.mock import MagicMock, patch, call
from src.client import DriveClient
from src.intelligent_client import IntelligentDriveClient

class TestPerformance(unittest.TestCase):
    def setUp(self):
        # Mock credentials to avoid real auth
        with patch('src.client.get_credentials') as mock_get_creds:
            with patch('src.client.build') as mock_build:
                self.mock_service = MagicMock()
                mock_build.return_value = self.mock_service
                # We need to ensure cached_list_files is cleared or we use a fresh instance
                self.intelligent_client = IntelligentDriveClient()
                self.intelligent_client.service = self.mock_service

    def test_list_files_default_fields(self):
        # Setup mock response
        self.mock_service.files().list.return_value.execute.return_value = {
            'files': [{'id': '123', 'name': 'test'}]
        }

        self.intelligent_client.list_files(query="test")

        # Verify default fields are used
        args, kwargs = self.mock_service.files().list.call_args
        self.assertIn('fields', kwargs)
        # Default fields should contain 'owners'
        self.assertIn('owners', kwargs['fields'])

    def test_find_and_heal_path_optimization(self):
        # Setup mock responses
        # 1. First call: Exact match for 'folder' -> returns empty list (triggering heal)
        # 2. Second call: List children -> returns candidates
        # 3. Third call: Exact match for next part? Or success.

        # We need to control the return values of execute().
        # Since _cached_list_files calls execute(), we need to mock list().execute()

        mock_list = self.mock_service.files().list

        # We define a side effect for execute that returns based on the query passed to list()
        # But list() is called before execute().
        # So we need list() to return a mock object whose execute() method has a side effect.

        mock_request = MagicMock()
        mock_list.return_value = mock_request

        def execute_side_effect():
            # Get the kwargs passed to list()
            # self.mock_service.files().list was called last.
            # But wait, find_and_heal_path calls list_files multiple times.
            # We need to know WHICH call generated this request.

            # Better approach: mock list_files directly on the client,
            # OR inspect the calls to service.files().list after execution.
            return {'files': []} # Default empty

        # Let's inspect calls instead of complex side effects for data flow,
        # since we just want to verify arguments.

        # However, find_and_heal_path logic depends on the return value.
        # If exact match returns [], it goes to children list.
        # So we need to ensure the first call returns [] and second returns something?
        # Actually, if both return [], it just fails, but it still performs the calls.

        mock_request.execute.return_value = {'files': []}

        # Call find_and_heal_path
        self.intelligent_client.find_and_heal_path("/MissingFolder")

        # Inspect calls to files().list
        # We expect:
        # 1. Exact match query
        # 2. Children list query (optimized)

        calls = mock_list.call_args_list

        # Check if any call had the optimized fields
        found_optimized_call = False
        for c in calls:
            args, kwargs = c
            if 'fields' in kwargs and kwargs['fields'] == "files(id, name)":
                found_optimized_call = True
                self.assertEqual(kwargs.get('pageSize'), 50, "Limit should be increased to 50")

        self.assertTrue(found_optimized_call, "Did not find call with optimized fields='files(id, name)'")

if __name__ == '__main__':
    unittest.main()
