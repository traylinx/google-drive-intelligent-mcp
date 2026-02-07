# Bolt's Journal

## Critical Learnings

### Performance Convention: Google Drive API Partial Responses
**Learning:** The Google Drive API supports partial responses (field masking). Fetching full file metadata is expensive and unnecessary for operations like path resolution or simple listing.
**Action:** Always use the `fields` parameter in `list_files` and `get` calls to request only the necessary fields (e.g., `files(id, name)` instead of full metadata). This minimizes payload size and improves response time.

### Caching Strategy
**Learning:** `functools.lru_cache` is used on `_cached_list_files`. The cache key includes all arguments.
**Action:** Ensure that when optimizing `list_files` to accept `fields`, the `fields` parameter is included in the cache key (which is automatic for function arguments) so that partial responses are cached separately from full responses.
