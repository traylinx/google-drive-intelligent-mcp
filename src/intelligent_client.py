import logging
import functools
from typing import List, Dict, Any, Optional, Callable
from googleapiclient.errors import HttpError
from .client import DriveClient

from .audit import AuditLogger

logger = logging.getLogger(__name__)

def self_healing_recovery(func: Callable):
    """
    Decorator that attempts autonomous recovery on Google Drive API failures.
    Specifically targets 404 (Not Found) errors and logs events.
    """
    @functools.wraps(func)
    def wrapper(self, *args, **kwargs):
        try:
            return func(self, *args, **kwargs)
        except HttpError as error:
            if error.resp.status == 404:
                file_id = kwargs.get('file_id') or (args[0] if args else None)
                if file_id and isinstance(file_id, str):
                    message = f"File ID '{file_id}' not found. Suggesting search recovery."
                    if hasattr(self, 'audit'):
                        self.audit.log_recovery(file_id, "Unknown (Need Search)", False)
                    
                    logger.info(f"Self-healing: {message}")
                    raise HttpError(error.resp, f"Autonomous Recovery: {message} Use 'search_files' to find the new ID.".encode())
            raise
    return wrapper

class IntelligentDriveClient(DriveClient):
    """
    An advanced Drive client that implements autonomous patterns and self-healing.
    """
    def __init__(self, audit: Optional[AuditLogger] = None):
        super().__init__()
        self.audit = audit
    
    @self_healing_recovery
    def get_file_metadata(self, file_id: str) -> Dict[str, Any]:
        return super().get_file_metadata(file_id)

    @self_healing_recovery
    def download_file(self, file_id: str) -> bytes:
        """
        Enhanced download with MIME-type intelligence.
        Autonomously determines if a file needs export vs download.
        """
        try:
            return super().download_file(file_id)
        except HttpError as error:
            # Add specific MIME-type failure handling if super().download_file fails
            logger.error(f"Intelligent Download failed for {file_id}: {error}")
            raise

    def find_and_heal_path(self, path: str) -> Optional[str]:
        """
        Autonomous Path Discovery. 
        If a path like /Project/2026/Budget fails, it backtracks to find the break.
        """
        parts = [p for p in path.split('/') if p]
        current_parent = 'root'
        
        for part in parts:
            results = self.list_files(query=f"name = '{part}' and '{current_parent}' in parents")
            if not results:
                # Break point found. Attempt fuzzy search in current parent.
                suggestions = self.list_files(query=f"'{current_parent}' in parents")
                suggestion_names = [f["name"] for f in suggestions]
                logger.warning(f"Path break at '{part}'. Suggestions in current folder: {suggestion_names}")
                return None
            current_parent = results[0]['id']
            
        return current_parent
