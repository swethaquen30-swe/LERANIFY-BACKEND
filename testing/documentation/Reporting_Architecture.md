# Structured Test Reporting Architecture

## Supported Output Formats
| Format | Generator / Tool | Contents |
| --- | --- | --- |
| **Excel (`.xlsx`)** | `testing/test-cases/build_excel_suite.py` | 5 worksheets, 1,200 cases, dropdowns, conditional formatting, formula-driven `Summary Dashboard` |
| **CSV (`.csv`)** | `build_excel_suite.py` & `generate_reports.py` | Git-diffable suite mirrors and consolidated KPI summary |
| **JSON (`.json`)** | `generate_reports.py`, security scanners, k6, Playwright | Machine-readable schema (`report_schema.json`) with redacted fields |
| **JUnit XML (`.xml`)** | `generate_reports.py`, Playwright, Espresso | CI-compatible test results distinguishing passed/failed/blocked/skipped |
| **HTML (`.html`)** | `generate_reports.py`, Playwright | Human-readable dashboard with KPIs, suite breakdown, security/perf highlights, recommendations |

## Mandatory Report Fields
Total, Executed, Passed, Failed, Blocked, Not Executed, Pass %, Execution Duration, Automated vs. Manual counts, Error Messages, UI Failure Screenshots (`Playwright screenshot: 'only-on-failure'`), Relevant Application Logs, Safe API Response Details, Security Findings & Severity, Performance Metrics, and Recommendations.

## Redaction Guarantee
`testing/documentation/report_generator/sanitize.py` strips passwords, bcrypt hashes, Bearer/JWT tokens, cookies, API keys, and DB error secrets before any artifact is written.
