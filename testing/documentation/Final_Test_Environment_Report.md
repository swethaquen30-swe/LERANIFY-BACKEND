# Final Test Environment Report

**Date:** 2026-12-28

## Detected Stack & Services
| Component | Status / Version | Path / Binding |
|---|---|---|
| Apache HTTP | Running (`httpd.exe`) | `http://127.0.0.1/Learnify/` (port 80) |
| MySQL | Running (`mysqld`, **8.0.44**) | `learnify_db` (**24 tables, 1,769 rows**, unchanged); `learnify_test_db` **NOT created** (awaiting approval) |
| PHP CLI | **8.2.12** | `C:\xampp\php\php.exe` |
| Django AI Quiz | **STOPPED** (`.venv_safe`, Django 6.0) | `C:\Users\sweth\Documents\django\learnify_backend` |
| ngrok | Running (PIDs active) | `https://superbrave-claviculate-shantell.ngrok-free.dev` (Django NOT exposed) |
| Node / npm | Installed | `C:\Program Files\nodejs\` (`npm.cmd` required due to PowerShell policy on `npm.ps1`) |
| Python | **3.15** | `C:\Users\sweth\AppData\Local\Python\pythoncore-3.15-64\python.exe` |
| Android Physical Device | Connected (`vivo V2141`, serial `1388583007000TA`, Android 14 / SDK 34) | `com.example.learnify` `versionName=1.0`, `minSdk=24`, `targetSdk=36` (screen locked at end of run) |
| Android SDK Emulators | `emulator.exe` **PRESENT**; `android-36` & `android-36.1` Google Play x86_64 images **DOWNLOADED** | **0 AVDs created yet**; `android-24` image **NOT downloaded** |
| Playwright Browsers | **Chromium (`chromium-1260`)** installed | **Firefox & WebKit NOT installed** (`WEB-294/295` Skipped) |
| Missing QA CLIs | **NOT INSTALLED** | `k6`, `lighthouse`, `semgrep`, `bandit`, `jmeter`, `locust`, `zap` |

## Isolated Test Database Feasibility (Phase 7)
- `root@localhost` holds full `CREATE`/`DROP`/`INDEX`/`ALTER` privileges.
- Safe creation of **`learnify_test_db`** via `mysqldump --no-data learnify_db` + synthetic seed records is **100% feasible** without touching or copying production user passwords/data.
- **Not created yet:** Awaiting explicit user approval for MySQL `CREATE DATABASE` DDL and staging PHP/Django config pointing strictly to `learnify_test_db`.

## Preserved Workbooks & Source Repositories
- `Complete_Software_Testing_Suite.xlsx`: `149,139 B` (master `Not Executed`, untouched)
- `Complete_Software_Testing_Suite_LIVE_ANDROID_WORKING.xlsx`: `174,884 B` (untouched)
- `Complete_Software_Testing_Suite_MOBILE_RETEST_WORKING.xlsx`: `175,179 B` (untouched)
- `Complete_Software_Testing_Suite_FINAL_RETEST_WORKING.xlsx`: `177,468 B` (untouched)
- **`Complete_Software_Testing_Suite_1200_FINAL.xlsx`**: **`178,170 B`** (validated active final deliverable)
- Git commits/pushes: **NONE**
