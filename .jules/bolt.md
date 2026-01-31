## 2025-05-18 - [Google Drive API Field Masking]
**Learning:** Google Drive API `list` responses are heavy by default (include permissions, owners, etc.). For path resolution and fuzzy matching, we only need `id` and `name`.
**Action:** Use `fields="files(id, name)"` when scanning directories for healing/recovery to significantly reduce payload size and likely improve latency.
