# Learnify Software Test Strategy

## 1. Scope & Architecture Covered
- **Android Mobile App (`Learnify2`):** Native Java 11, XML Views, Retrofit/OkHttp, Gradle Kotlin DSL — `MOB-001` to `MOB-300` (300 cases).
- **Web Application (`learnify-web/`):** React 19, Vite 8, TypeScript 7, Tailwind CSS 4, Axios — `WEB-001` to `WEB-300` (300 cases).
- **Security (API, Web, Android, Quiz Bridge):** OWASP Top 10 / API Top 10 / MASVS — `SEC-001` to `SEC-300` (300 cases).
- **Load & Performance (API, DB, Web, Mobile):** k6, Lighthouse, Android Profiler — `PERF-001` to `PERF-300` (300 cases).

## 2. Out of Scope / Blocked
- **Django Quiz Backend Internals (`C:\Users\sweth\Documents\django\learnify_backend`):** Inaccessible due to sandbox permissions (`Access is denied`). Tested only through verified PHP proxy contracts until access is provided.
- **Live Production Writes / Stress Tests / Destructive Scans:** Strictly prohibited.

## 3. Execution Tiers
1. **Static / Zero-Install Layer:** Test-case validation, OOXML Excel integrity, pure-Python PHP/secret/manifest audits, sanitized consolidated reporting.
2. **Mocked / Isolated UI Layer:** Espresso + MockWebServer, Playwright with `blockUnsafeWrites()` route interception.
3. **Staging E2E / Security / Performance Layer:** Dedicated staging DB with synthetic fixtures only.

## 4. Defect Management
Verified defects discovered during read-only inspection are tracked in `Defect_Log_From_Inspection.md` — **never silently fixed** during testing setup.
