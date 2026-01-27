
## 2024-05-22 - [Google Drive API Metadata Redundancy]
**Learning:** The Google Drive API `list_files` operation returns significant metadata (like `mimeType`) that is often re-fetched via `get_file_metadata` immediately after.
**Action:** Always check if the required metadata is already available in the list/search results before making a dedicated `get` call. Propagate the full resource object instead of just the ID.
