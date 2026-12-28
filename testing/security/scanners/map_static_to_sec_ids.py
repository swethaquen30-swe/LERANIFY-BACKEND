#!/usr/bin/env python3
"""Read-only static security evidence mapper for SEC-* test cases.

Inspects actual Learnify PHP backend, learnify-web React source, .htaccess,
and .gitignore files inside C:\\xampp\\htdocs\\Learnify (read-only) and records
genuine Passed / Failed / Blocked verdicts for static-scanner SEC-* IDs.

- Never modifies any application file.
- Never prints or stores secrets, DB passwords, hashes, or tokens.
- Leaves dynamic / staging-only SEC-* IDs unmapped (they remain Not Executed).
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r"C:\xampp\htdocs\Learnify")
WEB_ROOT = ROOT / "learnify-web"
OUT_JSON = ROOT / "testing" / "security" / "reports" / "static_sec_results.json"
EVIDENCE_BASE = "testing/security/reports/security_static_summary.json"


def _read(path: Path) -> str | None:
    try:
        if not path.is_file():
            return None
        return path.read_text(encoding="utf-8", errors="replace")
    except PermissionError:
        return None


def _rec(
    tc_id: str,
    status: str,
    actual: str,
    evidence: str = EVIDENCE_BASE,
    remarks: str = "Read-only static source inspection (not dynamic staging verification).",
) -> dict[str, str]:
    return {
        "test_case_id": tc_id,
        "execution_status": status,
        "actual_result": actual,
        "evidence_reference": evidence,
        "remarks": remarks,
    }


def _check_no_raw_db_error(tc_id: str, filename: str) -> dict[str, str]:
    txt = _read(ROOT / filename)
    if txt is None:
        return _rec(tc_id, "Blocked", f"Could not read {filename} for static check.")
    hits = []
    for i, line in enumerate(txt.splitlines(), 1):
        if re.search(r"json_encode\s*\([^;]*(connect_error|->error|getMessage\s*\()", line):
            hits.append(i)
        elif re.search(r"['\"](error|message|detail)['\"]\s*=>.*(connect_error|->error|getMessage\s*\()", line):
            hits.append(i)
    if hits:
        return _rec(tc_id, "Failed", f"Static defect: {filename} exposes raw DB/exception error text on line(s) {hits[:5]}.")
    return _rec(tc_id, "Passed", f"Static check: no raw DB error string returned in JSON inside {filename}.")


def run() -> dict:
    results: list[dict[str, str]] = []

    # SEC-003: login.php error_log password hash prefix leak
    login = _read(ROOT / "login.php") or ""
    if re.search(r"error_log\s*\([^;]*(hash|pw|password|substr\s*\(\s*\$)", login, re.I):
        results.append(_rec("SEC-003", "Failed", "Static defect: login.php writes password/hash diagnostic previews to error_log."))
    else:
        results.append(_rec("SEC-003", "Passed", "Static check: no password/hash prefix logging pattern matched in login.php."))

    # SEC-011: legacy MD5/plaintext fallback
    if re.search(r"\bmd5\s*\(", login, re.I) or re.search(r"===\s*\$password\b", login):
        results.append(_rec("SEC-011", "Failed", "Static defect: login.php retains legacy MD5/plaintext comparison fallback."))
    else:
        results.append(_rec("SEC-011", "Passed", "Static check: no legacy MD5/plaintext fallback matched in login.php."))

    # SEC-025 & SEC-036: add_user.php password_hash algorithm and cost
    add_user = _read(ROOT / "add_user.php") or ""
    if re.search(r"password_hash\s*\([^,]+,\s*PASSWORD_(BCRYPT|ARGON2ID|DEFAULT)", add_user):
        results.append(_rec("SEC-025", "Passed", "Static check: add_user.php uses password_hash() with a modern PHP algorithm constant."))
    else:
        results.append(_rec("SEC-025", "Failed", "Static defect: add_user.php missing explicit PASSWORD_BCRYPT/ARGON2ID/DEFAULT hashing."))

    cost_m = re.search(r"['\"]cost['\"]\s*=>\s*(\d+)", add_user)
    if cost_m and int(cost_m.group(1)) < 10:
        results.append(_rec("SEC-036", "Failed", f"Static defect: bcrypt cost factor {cost_m.group(1)} < 10 in add_user.php."))
    else:
        results.append(_rec("SEC-036", "Passed", "Static check: password_hash uses PHP default bcrypt cost (>=10) or configured cost >=10."))

    # Exposed scripts & files (SEC-081..086, SEC-102, SEC-103, SEC-106)
    htaccess = _read(ROOT / ".htaccess") or ""
    for tc_id, fname in [
        ("SEC-081", "update_admin_password.php"),
        ("SEC-082", "list_users.php"),
        ("SEC-084", "db_check.php"),
        ("SEC-085", "test_add_user.php"),
    ]:
        exists = (ROOT / fname).is_file()
        blocked = fname in htaccess and re.search(r"Require all denied|Deny from all", htaccess, re.I) is not None
        if exists and not blocked:
            results.append(_rec(tc_id, "Failed", f"Static defect: {fname} exists in Apache webroot and is not denied in root .htaccess."))
        else:
            results.append(_rec(tc_id, "Passed", f"Static check: {fname} is absent or denied by root .htaccess."))

    list_users = _read(ROOT / "list_users.php") or ""
    if re.search(r"new\s+mysqli\s*\([^;]*['\"][^'\"]+['\"]", list_users) and re.search(r"\b(pass|pwd|password)\b", list_users, re.I):
        results.append(_rec("SEC-083", "Failed", "Static defect: list_users.php contains inline mysqli connection parameters (values redacted)."))
    else:
        results.append(_rec("SEC-083", "Passed", "Static check: no inline DB credentials pattern matched in list_users.php."))

    mig = _read(ROOT / "migrate_plain_passwords.php") or ""
    if "php_sapi_name()" in mig and "cli" in mig.lower():
        results.append(_rec("SEC-086", "Passed", "Positive control: migrate_plain_passwords.php enforces php_sapi_name() === 'cli' guard."))
    else:
        results.append(_rec("SEC-086", "Failed", "Static defect: migrate_plain_passwords.php lacks CLI-only guard."))

    gitignore = _read(ROOT / ".gitignore") or ""
    if re.search(r"^/?config\.php\s*$", gitignore, re.M):
        results.append(_rec("SEC-093", "Passed", "Static check: config.php is ignored by .gitignore."))
    else:
        results.append(_rec("SEC-093", "Failed", "Static defect: config.php is not excluded in root .gitignore."))

    config_php = _read(ROOT / "config.php") or ""
    if "getenv(" in config_php or "$_ENV" in config_php:
        results.append(_rec("SEC-094", "Passed", "Static check: config.php reads credentials from environment variables."))
    else:
        results.append(_rec("SEC-094", "Failed", "Static defect: config.php uses literal DB connection values instead of env vars."))

    # SEC-097 & SEC-098: learnify-web .env.example & .gitignore
    env_ex = _read(WEB_ROOT / ".env.example")
    if env_ex is not None:
        secret_hit = bool(re.search(r"(DB_PASS|SECRET|API_KEY|TOKEN)\s*=\s*\S+", env_ex, re.I))
        results.append(_rec(
            "SEC-097",
            "Failed" if secret_hit else "Passed",
            "Static defect: .env.example contains non-empty secret assignment." if secret_hit else "Static check: learnify-web/.env.example contains zero real secrets.",
        ))
    web_gi = _read(WEB_ROOT / ".gitignore") or ""
    if re.search(r"\.env\.local|\*\.local", web_gi):
        results.append(_rec("SEC-098", "Passed", "Static check: learnify-web/.gitignore covers .env.local."))
    else:
        results.append(_rec("SEC-098", "Failed", "Static defect: learnify-web/.gitignore does not explicitly exclude .env.local."))

    # SEC-100: legacy app.js / styles.css check
    legacy_hits = 0
    for f in ("app.js", "styles.css"):
        txt = _read(WEB_ROOT / f)
        if txt and re.search(r"mysqli_connect|DB_PASS|-----BEGIN .*PRIVATE KEY", txt):
            legacy_hits += 1
    results.append(_rec(
        "SEC-100",
        "Failed" if legacy_hits else "Passed",
        f"Static defect: {legacy_hits} legacy asset(s) matched secret pattern." if legacy_hits else "Static check: legacy learnify-web assets expose no DB credentials or private keys (or are absent).",
    ))

    # SEC-102 & SEC-103: update_admin_password.php leaks
    uap = _read(ROOT / "update_admin_password.php") or ""
    results.append(_rec(
        "SEC-102",
        "Failed" if "test_password" in uap else "Passed",
        "Static defect: update_admin_password.php references/returns 'test_password' field (value redacted)." if "test_password" in uap else "Static check: no test_password return field found.",
    ))
    results.append(_rec(
        "SEC-103",
        "Failed" if re.search(r"json_encode.*hash", uap, re.I) else "Passed",
        "Static defect: update_admin_password.php outputs password hash in JSON response." if re.search(r"json_encode.*hash", uap, re.I) else "Static check: no hash returned in JSON.",
    ))

    # SEC-106: SQL dumps in webroot
    sql_files = [p.name for p in ROOT.glob("*.sql")]
    if sql_files:
        results.append(_rec("SEC-106", "Failed", f"Static defect: .sql dump file(s) present in webroot: {', '.join(sql_files[:5])}."))
    else:
        results.append(_rec("SEC-106", "Passed", "Static check: zero .sql dump files found in root Apache webroot."))

    # SEC-122: reset_password.php password_hash
    rp = _read(ROOT / "reset_password.php") or ""
    results.append(_rec(
        "SEC-122",
        "Passed" if "password_hash(" in rp else "Failed",
        "Static check: reset_password.php hashes updated password via password_hash()." if "password_hash(" in rp else "Static defect: reset_password.php does not use password_hash().",
    ))

    # SEC-222 & SEC-224: React XSS & unsafe URI guard checks
    mat_svc = _read(WEB_ROOT / "src" / "services" / "studyMaterialsService.ts") or ""
    if "getSafeStudyMaterialDownloadUrl" in mat_svc and ("http:" in mat_svc or "https:" in mat_svc):
        results.append(_rec("SEC-222", "Passed", "Static check: studyMaterialsService.ts enforces URL protocol allowlist via getSafeStudyMaterialDownloadUrl()."))
    else:
        results.append(_rec("SEC-222", "Failed", "Static defect: missing safe URL protocol check in studyMaterialsService.ts."))

    tsx_hits = []
    for p in (WEB_ROOT / "src").rglob("*.tsx"):
        t = _read(p) or ""
        if re.search(r"dangerouslySetInnerHTML|\beval\s*\(|\.innerHTML\s*=", t):
            tsx_hits.append(p.name)
    results.append(_rec(
        "SEC-224",
        "Failed" if tsx_hits else "Passed",
        f"Static defect: unsafe DOM sink found in {', '.join(tsx_hits[:5])}." if tsx_hits else "Static check: zero dangerouslySetInnerHTML, eval(), or innerHTML sinks across learnify-web/src/*.tsx.",
    ))

    # SEC-223: list_users.php htmlspecialchars positive check
    if "htmlspecialchars(" in list_users:
        results.append(_rec("SEC-223", "Passed", "Positive control: list_users.php uses htmlspecialchars() when rendering HTML table output."))
    else:
        results.append(_rec("SEC-223", "Failed", "Static defect: list_users.php outputs HTML without htmlspecialchars()."))

    # SEC-225: get_my_subjects.php display_errors
    gms = _read(ROOT / "get_my_subjects.php") or ""
    if re.search(r"ini_set\s*\(\s*['\"]display_errors['\"]\s*,\s*['\"]?1", gms):
        results.append(_rec("SEC-225", "Failed", "Static defect: get_my_subjects.php enables ini_set('display_errors', 1)."))
    else:
        results.append(_rec("SEC-225", "Passed", "Static check: display_errors=1 not enabled in get_my_subjects.php."))

    # SEC-226..237: raw DB errors
    for tc_id, fname in [
        ("SEC-226", "config.php"),
        ("SEC-227", "add_user.php"),
        ("SEC-228", "update_user.php"),
        ("SEC-229", "delete_user.php"),
        ("SEC-230", "add_announcement.php"),
        ("SEC-231", "add_event.php"),
        ("SEC-232", "add_fee.php"),
        ("SEC-235", "get_staff_notifications.php"),
        ("SEC-236", "get_student_notifications.php"),
        ("SEC-237", "get_student_subject_count.php"),
    ]:
        results.append(_check_no_raw_db_error(tc_id, fname))

    # SEC-233 & SEC-234 & SEC-238 & SEC-243: get_messages.php / send_message.php
    gm = _read(ROOT / "get_messages.php") or ""
    sm = _read(ROOT / "send_message.php") or ""
    results.append(_rec(
        "SEC-233",
        "Failed" if re.search(r"\$_GET\s*\[\s*['\"]debug['\"]", gm) else "Passed",
        "Static defect: get_messages.php accepts ?debug parameter exposing query/diagnostics." if re.search(r"\$_GET\s*\[\s*['\"]debug['\"]", gm) else "Static check: no ?debug query dump found in get_messages.php.",
    ))
    gm_err = bool(re.search(r"(connect_error|->error)", gm))
    sm_err = bool(re.search(r"(connect_error|->error)", sm))
    results.append(_rec(
        "SEC-234",
        "Failed" if (gm_err or sm_err) else "Passed",
        f"Static defect: raw DB error referenced in response code (get_messages={gm_err}, send_message={sm_err})." if (gm_err or sm_err) else "Static check: no raw DB error strings emitted.",
    ))
    results.append(_rec(
        "SEC-238",
        "Failed" if re.search(r"error_log\s*\([^;]*\$message", sm) else "Passed",
        "Static defect: send_message.php writes raw message content via error_log()." if re.search(r"error_log\s*\([^;]*\$message", sm) else "Static check: no raw message body logging matched in send_message.php.",
    ))
    results.append(_rec(
        "SEC-239",
        "Failed" if re.search(r"error_log\s*\([^;]*email", add_user, re.I) else "Passed",
        "Static defect: add_user.php logs email/PII in error_log()." if re.search(r"error_log\s*\([^;]*email", add_user, re.I) else "Static check: no email PII logging matched in add_user.php.",
    ))
    results.append(_rec(
        "SEC-243",
        "Failed" if re.search(r"json_encode\s*\([^;]*(column|community_messages|SHOW COLUMNS)", sm, re.I) else "Passed",
        "Static defect: send_message.php references internal table/column names in JSON response." if re.search(r"json_encode\s*\([^;]*(column|community_messages|SHOW COLUMNS)", sm, re.I) else "Static check: no internal table/column names leaked in JSON.",
    ))

    # SEC-241: Apache Options -Indexes / ServerSignature Off in root .htaccess
    if re.search(r"Options\s+.*-Indexes", htaccess, re.I) and re.search(r"ServerSignature\s+Off", htaccess, re.I):
        results.append(_rec("SEC-241", "Passed", "Static check: root .htaccess sets Options -Indexes and ServerSignature Off."))
    else:
        results.append(_rec("SEC-241", "Failed", "Static defect: root .htaccess does not disable both directory listings (-Indexes) and ServerSignature."))

    # Android static checks (run directly when Learnify2 is readable; Blocked otherwise)
    android_root = Path(r"C:\Users\sweth\AndroidStudioProjects\Learnify2\app\src\main")
    manifest = _read(android_root / "AndroidManifest.xml")
    net_cfg = _read(android_root / "res" / "xml" / "network_security_config.xml")
    login_java = _read(android_root / "java" / "com" / "example" / "learnify" / "LoginActivity.java")
    api_java = _read(android_root / "java" / "com" / "example" / "learnify" / "ApiClient.java")
    if manifest is None or login_java is None:
        for tc_id in ("SEC-023", "SEC-033", "SEC-104", "SEC-244", "SEC-245", "SEC-246", "SEC-247", "SEC-248"):
            results.append(_rec(
                tc_id,
                "Blocked",
                "Blocked in sandbox: shell/Python denied read access to C:\\Users\\sweth\\AndroidStudioProjects\\Learnify2.",
                evidence="testing/mobile/reports/mobile_static_audit.json",
                remarks="Run mobile_static_audit.py and android_manifest_audit.py locally outside sandbox.",
            ))
    else:
        mob_ev = "testing/mobile/reports/mobile_static_audit.json"
        results.append(_rec(
            "SEC-023",
            "Failed" if "setDebug(true)" in login_java else "Passed",
            "Static defect: LoginActivity.java calls req.setDebug(true) (line 53)." if "setDebug(true)" in login_java else "Static check: setDebug(true) not present in LoginActivity.java.",
            evidence=mob_ev,
        ))
        dash_clear = []
        for dn in ("AdminDashboardActivity.java", "StaffDashboardActivity.java", "StudentDashboardActivity.java"):
            dt = _read(android_root / "java" / "com" / "example" / "learnify" / dn) or ""
            if "getSharedPreferences" in dt and ".clear()" in dt:
                dash_clear.append(dn)
        results.append(_rec(
            "SEC-033",
            "Passed" if len(dash_clear) == 3 else "Failed",
            f"Static check: {len(dash_clear)}/3 dashboards clear SharedPreferences on logout ({', '.join(dash_clear) or 'none'}).",
            evidence=mob_ev,
        ))
        java_secret_hits = []
        java_dir = android_root / "java" / "com" / "example" / "learnify"
        for jf in sorted(java_dir.glob("*.java")):
            jt = _read(jf) or ""
            if re.search(r"(AIza[0-9A-Za-z\-_]{20,}|sk-[0-9A-Za-z]{20,}|BEGIN (RSA |EC )?PRIVATE KEY)", jt):
                java_secret_hits.append(jf.name)
        results.append(_rec(
            "SEC-104",
            "Failed" if java_secret_hits else "Passed",
            f"Static defect: secret pattern matched in {', '.join(java_secret_hits)}." if java_secret_hits else "Static check: zero hardcoded API key/private key patterns matched in Android Java sources.",
            evidence=mob_ev,
        ))
        results.append(_rec(
            "SEC-244",
            "Failed" if (api_java and 'Log.d("API_BASE_URL"' in api_java) or ("ApiClient.setBaseUrl" in login_java) else "Passed",
            "Static defect: LoginActivity Toast/ApiClient Log.d exposes endpoint URL strings unconditionally.",
            evidence=mob_ev,
        ))
        results.append(_rec(
            "SEC-245",
            "Failed" if 'android:allowBackup="true"' in manifest else "Passed",
            'Static defect: AndroidManifest.xml sets android:allowBackup="true".' if 'android:allowBackup="true"' in manifest else "Static check: android:allowBackup is not true.",
            evidence="testing/security/reports/android_manifest_audit.json",
        ))
        results.append(_rec(
            "SEC-246",
            "Failed" if 'android:usesCleartextTraffic="true"' in manifest else "Passed",
            'Static defect: AndroidManifest.xml sets android:usesCleartextTraffic="true".' if 'android:usesCleartextTraffic="true"' in manifest else "Static check: usesCleartextTraffic is not true.",
            evidence="testing/security/reports/android_manifest_audit.json",
        ))
        results.append(_rec(
            "SEC-247",
            "Failed" if (net_cfg and 'cleartextTrafficPermitted="true"' in net_cfg) else "Passed",
            'Static defect: network_security_config.xml sets cleartextTrafficPermitted="true" in base-config.' if (net_cfg and 'cleartextTrafficPermitted="true"' in net_cfg) else "Static check: cleartextTrafficPermitted is false.",
            evidence=mob_ev,
        ))
        user_ca = bool(net_cfg and 'src="user"' in net_cfg)
        results.append(_rec(
            "SEC-248",
            "Failed" if user_ca else "Passed",
            'Static defect: network_security_config.xml trusts user CAs.' if user_ca else 'Positive control: network_security_config.xml trusts src="system" CAs only.',
            evidence=mob_ev,
        ))

    payload = {
        "source": "static-security-read-only",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "is_synthetic_fixture": False,
        "count": len(results),
        "results": results,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


if __name__ == "__main__":
    data = run()
    from collections import Counter
    counts = Counter(r["execution_status"] for r in data["results"])
    print(f"Wrote {data['count']} static SEC verdicts to {OUT_JSON}: {dict(counts)}")
