# Environment & Dependencies Inventory

## Available Now (Verified Read-Only — Zero Installs Needed)
- **Python `3.15.3`**: `C:\Users\sweth\AppData\Local\Python\pythoncore-3.15-64\python.exe` *(stdlib only; `pip 26.3`)*
- **Node.js `v26.15.1`** + **`npm.cmd 11.21.3`** *(`npm.ps1` blocked by PowerShell Execution Policy)*
- **Git**: `C:\Program Files\Git\cmd\git.exe`
- **Android SDK**: `C:\Users\sweth\AppData\Local\Android\Sdk` (`android-36` & `36.1` system images installed; **no AVD created**)
- **Android Studio JBR**: `C:\Program Files\Android\Android Studio\jbr\bin\java.exe`

## Missing / Requires Later Approval & Setup
| Tool / Setting | Suite | Purpose |
| --- | --- | --- |
| `@playwright/test` + browser binaries | Website | Run `testing/website/tests/*.spec.ts` |
| `k6` (or `locust`) | Performance | Run `testing/performance/scenarios/*.js` against staging |
| `JAVA_HOME`, `ANDROID_HOME` + AVD / USB device | Mobile | Run Android Espresso tests |
| `Appium` + `UiAutomator2` *(optional)* | Mobile | System-level Toast / file-picker / `DownloadManager` / Dialer checks |
| `openpyxl` *(optional)* | Excel | Alternative `.xlsx` library (not needed while using stdlib OOXML builder) |
| Isolated staging MySQL + Apache + Django | All dynamic | Safe execution without touching live `learnify_db` |
