# Bolt's Journal

## 2026-02-03 - Google Drive Field Masking
**Learning:** Google Drive API `list` method returns a massive amount of metadata by default. Requesting only `id, name` reduces payload significantly.
**Action:** Always use `fields` parameter in `list_files` when full metadata is not required, especially in recursive operations like path healing.
