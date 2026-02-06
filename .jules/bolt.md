## 2024-05-22 - Missing Test Suite
**Learning:** The memory states tests are in `tests/`, but the directory does not exist in the root. Verification requires creating standalone scripts mocking `googleapiclient`.
**Action:** When testing, do not rely on existing test infrastructure; create self-contained reproduction/verification scripts using `unittest.mock`.
