# Database Integrity Report

**Date:** 2026-12-28
**MySQL Version:** `8.0.44`

## 1. Production Database (`learnify_db`) — 100% UNCHANGED
Verified against `testing/documentation/phase1_master_baseline_20261228.json`:
- **Tables checked:** **`24 / 24`**
- **Row-count differences:** **`0`** (`PROD_DB_INTEGRITY: tables=24 diffs=0`)
- **Quiz tables verified before & after live AI Quiz testing:** `quiz_question=1501`, `quiz_quiz=18`, `quiz_quizquestion=90`, `quiz_quizresult=11`
- **SQL writes executed against `learnify_db`:** **NONE** (`0` INSERT/UPDATE/DELETE/ALTER/CREATE/DROP/TRUNCATE).

## 2. Isolated Test Database (`learnify_test_db`) — Verified Safe
- Setup evidence: `testing/documentation/learnify_test_db_setup.json`
- Cloned **ONLY** empty table schemas (`SHOW CREATE TABLE`, `24` tables).
- Seeded strictly with **100% synthetic data** (`qa.admin@learnify.test`, `qa.staff@learnify.test`, `qa.student@learnify.test`, class `10-A`, `3` subjects, `8` synthetic quiz questions). **Zero production passwords or PII copied.**
- Used for:
  - Django MySQL end-to-end AI Quiz (`6/6 PASS`, `active_db=learnify_test_db`, `PROD_UNCHANGED=True`).
  - MySQL `EXPLAIN` index validation (`8/8` `type=ALL` → `ref`/`index` strictly in `learnify_test_db`).
  - Isolated PHP 8.2 SQLi tests (`9/9 PASS`), validation bug reproductions (`DEF-010`, `DEF-034`, `UNLOG-05`), and `10-VU` concurrency benchmarks (`9/9 PASS`, `450` requests, `0` errors).
