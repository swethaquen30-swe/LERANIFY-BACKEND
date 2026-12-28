# Performance Testing Report (Final Verified)

**Date:** 2026-12-28
**Final Status (`PERF-001`–`300`):** **`30 Passed · 15 Failed · 255 Blocked · 0 Not Executed`** *(+9 10-VU Concurrency Passed vs. `1200_FINAL.xlsx`)*

## 1. Isolated 10-VU Concurrency Benchmarks (`learnify_test_db`, `9/9 PASS`)
Tool: Python `ThreadPoolExecutor` (`50` reqs, `10` concurrent against isolated PHP 8.2 built-in server + MySQL 8.0.44 `learnify_test_db`; `k6` not installed). Evidence: `testing/performance/reports/isolated_10vu_benchmarks.json`.

| ID | Endpoint | p50 | p95 | p99 | RPS | Errors |
|---|---|---:|---:|---:|---:|---:|
| `PERF-002` | `ping.php` | 151.55 ms | 227.52 ms | 238.09 ms | 58.61 | 0/50 |
| `PERF-010` | `get_user_profile.php?user_id=999999` | 198.12 ms | 261.59 ms | 266.98 ms | 44.08 | 0/50 |
| `PERF-014` | `get_staff_profile.php?user_id=999999` | 149.29 ms | 216.71 ms | 234.78 ms | 63.34 | 0/50 |
| `PERF-018` | `get_total_students.php` | 167.04 ms | 231.60 ms | 254.48 ms | 57.02 | 0/50 |
| `PERF-022` | `get_total_staff.php` | 173.71 ms | 269.15 ms | 316.11 ms | 53.45 | 0/50 |
| `PERF-026` | `get_total_events.php` | 185.38 ms | 218.88 ms | 233.13 ms | 52.04 | 0/50 |
| `PERF-030` | `get_overall_attendance.php` | 207.98 ms | 246.54 ms | 260.90 ms | 45.39 | 0/50 |
| `PERF-038` | `get_admin_dashboard_stats.php` | 177.13 ms | 211.92 ms | 226.43 ms | 57.88 | 0/50 |
| `PERF-093` | `get_messages.php?user_id=3&role=STUDENT` | 152.46 ms | 199.20 ms | 210.62 ms | 61.69 | 0/50 |

## 2. MySQL `EXPLAIN` Before → After Index Proof (`learnify_test_db` ONLY)
Evidence: `testing/documentation/report_generator/output/isolated_mysql_django_and_explain.json`. **All 8 full table scans eliminated** when the 7 composite/single indexes are applied in `learnify_test_db` (`PERF-288..297` remain honestly **Failed** on production `learnify_db` pending DDL approval):
- `PERF-288`, `PERF-289`: `ALL` → `ref` (`idx_qa_users_role_class`)
- `PERF-290`: `ALL` → `ref` (`idx_qa_att_class_date`)
- `PERF-292`: `ALL` → `index` (`idx_qa_msg_rec`)
- `PERF-293`: `ALL` → `ref` (`idx_qa_mat_class_subj`)
- `PERF-294`: `ALL` → `ref` (`idx_qa_ann_send_created`)
- `PERF-296`: `ALL` → `ref` (`idx_qa_fees_status`)
- `PERF-297`: `ALL` → `ref` (`idx_qa_subj_class`)

## 3. Single-User, Android & Web Baselines
- Single-user local GET baselines (`9/9 PASS`, `get_admin_dashboard_stats.php` p50=`48.52ms` vs 7-call burst `330.68ms`).
- Android `vivo V2141`: `TOTAL PSS=119.4 MB`, debug APK `10.37 MB`, **`0` ANRs** across `16` exits.
- `quiz_ai.py`: `10` CSVs parsed in `67.35ms` total.
- `learnify-web`: initial JS bundle **`528.47 kB`** (`>500 kB` threshold; lazy splitting proposed in Batch B #11).
- **255 Blocked:** High-VU stress/spike/soak (`k6` absent), Lighthouse Web Vitals, release minified APK, Android Profiler.
