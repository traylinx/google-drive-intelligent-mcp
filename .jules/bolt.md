# Bolt's Journal
## 2024-05-22 - Google Drive Partial Responses
**Learning:** The Google Drive API defaults to returning massive payloads (owners, permissions, etc.) even for simple list operations. The `DriveClient` was hardcoding these fields, preventing optimizations.
**Action:** Always inspect `fields` parameters in Google API clients. Refactor clients to allow optional field masking (`fields=...`) to significantly reduce payload size for specific use cases like fuzzy matching.
