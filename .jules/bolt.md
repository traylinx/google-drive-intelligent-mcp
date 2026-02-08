## 2025-05-23 - Google Drive API Partial Responses
**Learning:** Google Drive API returns extensive metadata by default. Recursive operations like path healing (`find_and_heal_path`) perform many API calls. Without specifying `fields`, these calls fetch unnecessary data, increasing latency and bandwidth usage.
**Action:** Always specify minimal `fields` (e.g., `files(id, name)`) for `list_files` calls when full metadata is not required, especially in loops or recursive functions.
