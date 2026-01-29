## 2024-05-23 - Google Drive API Partial Responses
**Learning:** Requesting full metadata (including unused fields like `nextPageToken` or `webViewLink`) significantly increases payload size in recursive operations like path traversal.
**Action:** Always use the `fields` parameter in Google Drive API calls to request only the necessary data, especially in loops or high-frequency calls.
