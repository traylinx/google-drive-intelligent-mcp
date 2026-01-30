## 2025-05-21 - Google Drive API Partial Responses
**Learning:** The Google Drive API client defaults to fetching full metadata (including `owners`, `parents`, `webViewLink`) which is expensive. Path resolution logic often performs N+1 calls.
**Action:** Always use the `fields` parameter to request only `id` and `name` (and `mimeType` if needed) when performing lookups or traversals to significantly reduce payload size.
