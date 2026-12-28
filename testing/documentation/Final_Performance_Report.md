# Final Performance Report

**Date:** 2026-12-28
**Final Status (`PERF-001`–`300`):** **`21 Passed · 15 Failed · 264 Blocked · 0 Not Executed`**

## Measured Baselines (Zero Load/Stress Against Production)

### 1. Single-User Local HTTP Latency (`n=5`, `batch10_ro_perf_and_explain.json`)
| ID | Endpoint | p50 | p95 | Errors | Status |
|---|---|---:|---:|---:|---|
| `PERF-001` | `ping.php` | 17.44 ms | 67.49 ms | 0 | Passed |
| `PERF-009` | `get_user_profile.php?user_id=999999` | 32.24 ms | 44.07 ms | 0 | Passed |
| `PERF-013` | `get_staff_profile.php?user_id=999999` | 5.34 ms | 38.24 ms | 0 | Passed |
| `PERF-017` | `get_total_students.php` | 33.51 ms | 35.16 ms | 0 | Passed |
| `PERF-021` | `get_total_staff.php` | 18.67 ms | 33.09 ms | 0 | Passed |
| `PERF-025` | `get_total_events.php` | 29.73 ms | 81.42 ms | 0 | Passed |
| `PERF-029` | `get_overall_attendance.php` | 27.54 ms | 34.60 ms | 0 | Passed |
| `PERF-033` | `get_admin_dashboard_stats.php` vs 7-call burst | 48.52 ms vs 330.68 ms | — | 0 | Passed (6.8× faster) |
| `PERF-245` | `learnify-web/dist/index.html` | 18.51 ms | 42.79 ms | 0 | Passed |

### 2. MySQL `EXPLAIN SELECT` Plans (`PERF-287`–`297`, `DB_UNCHANGED=True`)
- **Indexed (`2` Passed):** `PERF-287` (`users.email` unique `const`), `PERF-291` (`attendance.student_id` `ref`).
- **Full Table Scans (`8` Failed — DDL index approval required):** `PERF-288`, `PERF-289`, `PERF-290`, `PERF-292`, `PERF-293`, `PERF-294`, `PERF-296`, `PERF-297`.
- **Schema Mismatch (`1` Blocked):** `PERF-295` (`quiz_attempts` table missing in `learnify_db`).

### 3. Android & `quiz_ai.py` Measurements (`batch10c_android_and_quizai.json`)
- `PERF-185`: All `10` CSV datasets parsed in `67.35ms` total (`10/10` subjects invoked cleanly).
- `PERF-282`: `vivo V2141` `dumpsys meminfo` (`PID 12704`): `TOTAL PSS=122,268 KB (119.4 MB)`, `TOTAL RSS=197,136 KB (192.5 MB)`.
- `PERF-283`: `app-debug.apk` = `10,873,709 B (10.37 MB)` (post-`DEF-023` rebuild: `10,873,897 B`). Release APK comparison pending signing keystore.
- `PERF-285`: **`0` ANRs** across `16` recorded exits (`dumpsys activity exit-info`).

### 4. React Production Build (`learnify-web`)
- Built cleanly in `993ms` (`dist/index.html` `0.51 kB`, CSS `50.68 kB`, JS `528.47 kB` — exceeds Vite's `500 kB` chunk warning threshold; route code-splitting remains recommended).

### 5. Remaining `264` Blocked Cases
Require `k6` (not installed), Lighthouse (not installed), and an isolated staging DB/server to execute load, stress, spike, soak, and concurrency tests safely.
