## 2024-05-22 - [Google Drive Partial Response]
**Learning:** Google Drive API returns a massive amount of metadata by default (owners, parents, webViewLink, etc.) which is often unnecessary for simple traversal or existence checks.
**Action:** Always use the `fields` parameter in `list_files` and `get_file_metadata` to request only the specific fields needed (e.g., `files(id, name)`). This significantly reduces payload size and parsing overhead, especially in loops like path healing.
