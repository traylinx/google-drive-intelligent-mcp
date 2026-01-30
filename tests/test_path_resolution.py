
import sys
import os
import unittest
from unittest.mock import MagicMock, patch
from typing import Dict, Any, List

from src.intelligent_client import IntelligentDriveClient
from src.client import DriveClient

# Mock data
MOCK_FS = {
    'root': {
        'id': 'root', 'name': 'My Drive', 'mimeType': 'application/vnd.google-apps.folder',
        'children': ['folder_A']
    },
    'folder_A': {
        'id': 'folder_A', 'name': 'A', 'mimeType': 'application/vnd.google-apps.folder',
        'parents': ['root'],
        'children': ['folder_B']
    },
    'folder_B': {
        'id': 'folder_B', 'name': 'B', 'mimeType': 'application/vnd.google-apps.folder',
        'parents': ['folder_A'],
        'children': ['file_C']
    },
    'file_C': {
        'id': 'file_C', 'name': 'C', 'mimeType': 'text/plain',
        'parents': ['folder_B'],
        'children': []
    }
}

FULL_FIELDS = "nextPageToken, files(id, name, mimeType, parents, owners, modifiedTime, webViewLink, size)"
MINIMAL_FIELDS = "files(id, name, mimeType)"

class MockService:
    def __init__(self):
        self._files = MagicMock()
        self.requested_fields = []
        self.requested_limits = []

    def files(self):
        return self

    def list(self, q=None, pageSize=10, fields=None):
        self.requested_fields.append(fields)
        self.requested_limits.append(pageSize)

        # Simple query parser
        # Expects: "name = 'X' and 'Y' in parents" or "'Y' in parents"
        parent = None
        name = None

        import re
        parent_match = re.search(r"'([^']+)' in parents", q)
        if parent_match:
            parent = parent_match.group(1)

        name_match = re.search(r"name = '([^']+)'", q)
        if name_match:
            name = name_match.group(1)

        results = []
        if parent:
            # Find children of parent
            # Scan MOCK_FS for files with this parent
            for fid, f in MOCK_FS.items():
                if fid == 'root': continue
                if parent in f.get('parents', []):
                    if name:
                        if f['name'] == name:
                            results.append(f)
                    else:
                        results.append(f)

        # Construct response based on fields
        mock_execute = MagicMock()
        mock_execute.execute.return_value = {'files': results}
        return mock_execute

class TestPathResolutionPerformance(unittest.TestCase):

    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_find_and_heal_path_fields(self, mock_build, mock_get_credentials):
        mock_service = MockService()
        mock_build.return_value = mock_service

        client = IntelligentDriveClient()
        client.service = mock_service

        path = "/A/B/C"
        file_id = client.find_and_heal_path(path)

        self.assertEqual(file_id, 'file_C')

        # Verify fields
        for f in mock_service.requested_fields:
            self.assertEqual(f, MINIMAL_FIELDS)

    @patch('src.client.get_credentials')
    @patch('src.client.build')
    def test_find_and_heal_path_healing(self, mock_build, mock_get_credentials):
        """Test healing when exact match fails (case sensitivity mismatch)"""
        mock_service = MockService()
        mock_build.return_value = mock_service

        client = IntelligentDriveClient()
        client.service = mock_service

        # 'b' instead of 'B'
        path = "/A/b/C"
        file_id = client.find_and_heal_path(path)

        self.assertEqual(file_id, 'file_C')

        # Check calls.
        # 1. A (exact) -> success
        # 2. b (exact) -> fail
        # 3. b (healing: list children of A) -> success (matches B)
        # 4. C (exact) -> success

        print("\nHealing Test Calls:")
        for i, f in enumerate(mock_service.requested_fields):
            print(f"Call {i+1} fields: {f}, limit: {mock_service.requested_limits[i]}")

        # All calls should use minimal fields
        for f in mock_service.requested_fields:
            self.assertEqual(f, MINIMAL_FIELDS)

if __name__ == '__main__':
    unittest.main()
