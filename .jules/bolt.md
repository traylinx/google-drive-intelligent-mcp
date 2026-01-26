## 2024-10-24 - [Google Drive API Over-fetching]
**Learning:** The default `list_files` implementation was fetching a large set of metadata fields for every call, even when only `id` or `name` was needed. This is a common pattern in this codebase where helper methods default to "get everything".
**Action:** When working with Drive API (or similar heavy APIs), always expose a `fields` parameter in helper methods to allow callers to request partial responses.
