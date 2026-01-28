## 2025-02-18 - [Drive API Partial Response]
**Learning:** Google Drive API `files().list()` returns extensive metadata by default. For path traversal operations, fetching only `id, name, mimeType` significantly reduces payload size and parsing overhead compared to the full default set.
**Action:** always use `fields` parameter to request only necessary data when using Google APIs.
