# Android Espresso Integration & Execution Plan

## Current Status
- **Existing tests in `Learnify2/app/src/androidTest/`** (untouched):
  - `SplashScreenUiTest` (`TC_01`–`TC_03` → maps to `MOB-001`, `MOB-004`, `MOB-005`)
  - `LoginScreenUiTest` (`TC_04`–`TC_06`, `TC_13` → maps to `MOB-009`, `MOB-010`, `MOB-011`, `MOB-029`)
  - `LoginServerUiTest` (`TC_07`, `TC_09` → maps to `MOB-014`, `MOB-016`)
  - `ForgotPasswordUiTest` (`TC_14` → maps to `MOB-037`)
- **Blocker:** No Android AVD is currently created, and `JAVA_HOME` / `ANDROID_HOME` are unset.
- **Note:** Templates in `testing/mobile/` are intentionally kept **outside** `Learnify2/` to protect existing source code.

## Future Setup Steps (When Approved)
1. Set `JAVA_HOME="C:\Program Files\Android\Android Studio\jbr"` and `ANDROID_HOME="$env:LOCALAPPDATA\Android\Sdk"`.
2. Create an AVD from the already-installed `android-36` x86_64 Google APIs Play Store system image (or attach a physical USB device with USB debugging).
3. Point the staging build or instrumentation args to an isolated staging backend (**never** live `learnify_db` or active ngrok).
4. Execute existing tests via Gradle or `adb shell am instrument` with `-e` credentials passed from env vars (never hardcoded).
5. Export XML/JUnit results into `testing/mobile/reports/` and feed them to `testing/documentation/report_generator/generate_reports.py`.
