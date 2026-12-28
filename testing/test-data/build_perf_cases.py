"""Canonical 300 unique Load & Performance test cases (PERF-001 to PERF-300).

Grounded in verified Learnify bottlenecks:
- 4-second Community Chat polling + 2x SHOW COLUMNS per request on get_messages.php
- 7 parallel HTTP calls on AdminHomePage vs get_admin_dashboard_stats.php
- Unpaginated list endpoints (no LIMIT/OFFSET)
- N+1 SELECT+INSERT transaction loop in submit_attendance.php
- shell_exec Python spawn in get_quiz.php + blocking cURL timeouts (10s/30s)
- Large Vite bundle chunk warning + 195 KB php_errors.log
Never executed against live learnify_db or active ngrok tunnel.
"""

from __future__ import annotations

DEFAULT_STATUS = "Not Executed"


def _row(
    idx: int,
    platform: str,
    module: str,
    t_type: str,
    scenario: str,
    pre: str,
    steps: str,
    data: str,
    expected: str,
    priority: str = "High",
    severity: str = "Medium",
    auto: str = "Automatable - k6",
    remarks: str = "",
) -> dict[str, str]:
    return {
        "Test Case ID": f"PERF-{idx:03d}",
        "Platform": platform,
        "Module": module,
        "Testing Type": t_type,
        "Test Scenario": scenario,
        "Preconditions": pre,
        "Test Steps": steps,
        "Test Data": data,
        "Expected Result": expected,
        "Actual Result": "",
        "Execution Status": DEFAULT_STATUS,
        "Priority": priority,
        "Severity": severity,
        "Automation Status": auto,
        "Evidence Reference": "",
        "Remarks": remarks,
    }


def build_perf_cases() -> list[dict[str, str]]:
    specs: list[tuple] = []

    # 1. API Baseline Latency & Throughput (32: PERF-001..032)
    base_eps = [
        ("ping.php", "GET", "p95 < 100ms"),
        ("login.php", "POST", "p95 < 600ms (bcrypt CPU)"),
        ("get_user_profile.php?user_id=9201", "GET", "p95 < 200ms"),
        ("get_staff_profile.php?user_id=9101", "GET", "p95 < 200ms"),
        ("get_total_students.php", "GET", "p95 < 150ms"),
        ("get_total_staff.php", "GET", "p95 < 150ms"),
        ("get_total_events.php", "GET", "p95 < 150ms"),
        ("get_overall_attendance.php", "GET", "p95 < 250ms"),
    ]
    for ep, verb, sla in base_eps:
        for vus, label in [(1, "Single-user baseline"), (10, "Light load (10 VUs)"), (25, "Moderate load (25 VUs)"), (50, "Target peak (50 VUs)")]:
            specs.append((
                "PHP Backend API", "API Baseline", "Load",
                f"[{ep.split('?')[0]}] {label}: measure p50/p95/p99, RPS, and error% via {verb}",
                "Isolated staging DB + k6 installed",
                f"1. Warm up 10s.\n2. Run {verb} /{ep} at {vus} VUs for 60s.\n3. Capture latency & error%.",
                f"VUs={vus}, duration=60s",
                f"Error rate < 1%; {sla} at baseline, degrades smoothly under {vus} VUs.",
                "High" if vus in (1, 50) else "Medium",
                "High" if "login.php" in ep and vus == 50 else "Medium",
                "Automatable - k6",
                "Target: staging only",
            ))

    # 2. Admin Dashboard Fan-Out Load (24: PERF-033..056)
    fanout_scenarios = [
        "Compare single get_admin_dashboard_stats.php vs 7-request AdminHomePage burst (1 Admin)",
        "Measure 7-request AdminHomePage fan-out latency with 5 concurrent Admins",
        "Measure 7-request AdminHomePage fan-out latency with 15 concurrent Admins",
        "Measure 7-request AdminHomePage fan-out latency with 30 concurrent Admins",
        "Measure 7-request AdminHomePage fan-out latency with 50 concurrent Admins",
        "Measure get_admin_dashboard_stats.php throughput at 10 concurrent Admins",
        "Measure get_admin_dashboard_stats.php throughput at 25 concurrent Admins",
        "Measure get_admin_dashboard_stats.php throughput at 50 concurrent Admins",
        "Measure HTTP Keep-Alive connection reuse across 7 parallel Admin calls",
        "Verify Apache MaxRequestWorkers does not exhaust under 20 simultaneous Admin logins",
        "Measure AdminHomePage total bytes transferred at 100 DB rows",
        "Measure AdminHomePage total bytes transferred at 1,000 DB rows",
        "Measure AdminHomePage total bytes transferred at 10,000 DB rows",
        "Measure AdminHomePage time-to-all-KPIs-settled (slowest call governs UX)",
        "Measure MySQL query CPU during concurrent Admin dashboard refreshes",
        "Measure get_overall_attendance.php aggregation time at 10k attendance rows",
        "Measure get_overall_attendance.php aggregation time at 100k attendance rows",
        "Measure get_overall_attendance.php aggregation time at 500k attendance rows",
        "Measure StaffDashboardActivity 2-call burst (profile + total_students) at 25 VUs",
        "Measure StudentDashboardActivity attendance % load at 50 VUs",
        "Measure StudentDashboardActivity attendance % load at 100 VUs",
        "Measure partial slowness impact: 1 slow count endpoint on AdminHomePage UX",
        "Measure repeated F5 refresh storm (10 rapid reloads/sec) by Admin browser",
        "Measure response payload compression (gzip/deflate) delta on AdminHomePage JSON",
    ]
    for scen in fanout_scenarios:
        specs.append((
            "PHP Backend API", "Dashboard Fan-Out", "Load / Benchmark", scen,
            "Isolated staging DB + seeded data",
            "1. Run k6 scenario admin_dashboard_fanout.js.\n2. Record p95, RPS, byte size, Apache threads.",
            "Staging dataset",
            "7-request burst meets SLA or documents consolidation benefit of stats endpoint.",
            "High", "High" if "50 concurrent" in scen or "100k" in scen or "500k" in scen else "Medium",
            "Automatable - k6",
            "Verified 7 parallel calls in adminDashboardService.ts",
        ))

    # 3. Unpaginated List Scaling (36: PERF-057..092)
    list_eps = [
        "get_users.php",
        "get_announcements.php",
        "get_events.php",
        "get_fees.php",
        "get_study_materials.php",
        "get_students_for_attendance.php",
    ]
    row_tiers = [
        (100, "100 rows baseline"),
        (1000, "1,000 rows scaling"),
        (5000, "5,000 rows scaling"),
        (10000, "10,000 rows unpaginated stress"),
        (25000, "25,000 rows memory/JSON limit"),
        (50000, "50,000 rows ceiling test"),
    ]
    for ep in list_eps:
        for rows, label in row_tiers:
            specs.append((
                "PHP Backend API", "Unpaginated List Scaling", "Volume",
                f"[{ep}] {label}: measure response time, JSON payload KB, and PHP memory",
                f"Staging DB seeded with {rows} synthetic rows",
                f"1. Call /{ep} 10 times.\n2. Record p95, bytes, and PHP peak memory.",
                f"rows={rows}",
                "Document latency growth curve; recommend LIMIT/OFFSET pagination where p95 > 500ms or body > 1 MB.",
                "High" if rows in (1000, 10000) else "Medium",
                "High" if rows >= 10000 else "Medium",
                "Automatable - k6",
                "Verified zero LIMIT/OFFSET pagination",
            ))

    # 4. Community Chat 4s Polling & DDL Contention (34: PERF-093..126)
    chat_scenarios = [
        "Measure get_messages.php latency at 10 concurrent 4s pollers (2.5 RPS)",
        "Measure get_messages.php latency at 25 concurrent 4s pollers (6.25 RPS)",
        "Measure get_messages.php latency at 50 concurrent 4s pollers (12.5 RPS)",
        "Measure get_messages.php latency at 100 concurrent 4s pollers (25 RPS)",
        "Measure get_messages.php latency at 200 concurrent 4s pollers (50 RPS)",
        "Measure get_messages.php latency at 500 concurrent 4s pollers (125 RPS)",
        "Quantify overhead of 2x SHOW COLUMNS metadata queries per get_messages.php poll",
        "Quantify overhead of 2x SHOW COLUMNS metadata queries per send_message.php write",
        "Measure get_messages.php with 100 message backlog",
        "Measure get_messages.php with 1,000 message backlog",
        "Measure get_messages.php with 10,000 message backlog",
        "Measure get_messages.php with 50,000 message backlog (unpaginated ORDER BY id ASC)",
        "Measure send_message.php write throughput at 5 concurrent senders",
        "Measure send_message.php write throughput at 15 concurrent senders",
        "Measure send_message.php write throughput at 30 concurrent senders",
        "Measure mixed chat load: 50 pollers + 5 senders/sec",
        "Measure mixed chat load: 100 pollers + 10 senders/sec",
        "Measure mixed chat load: 200 pollers + 20 senders/sec",
        "Measure chat payload growth over 1 hour of continuous 4s polling (bandwidth/user)",
        "Measure MySQL metadata lock contention during simulated DDL + polling",
        "Measure get_messages.php response when message bodies are max length (4 KB each)",
        "Measure send_message.php + immediate follow-up SELECT fetch latency",
        "Measure client-side mergeMessages() CPU time on 1,000 messages in React",
        "Measure client-side mergeMessages() CPU time on 10,000 messages in React",
        "Measure Android RecyclerView ChatAdapter sort/notifyDataSetChanged at 1,000 msgs",
        "Measure Android RecyclerView ChatAdapter memory at 5,000 msgs",
        "Verify POLL_FAILURE_LIMIT=6 backoff stops polling storm during DB outage",
        "Measure reconnect/refresh thundering herd when chat backend recovers",
        "Measure get_messages.php query plan with and without index on recipient_role/sender_id",
        "Measure error_log disk write rate from unconditional error_log() in get_messages.php",
        "Measure error_log disk write rate from unconditional error_log() in send_message.php",
        "Measure Staff + Student dual-tab polling amplification per browser session",
        "Measure 30-min soak of 25 continuous chat pollers for memory leaks",
        "Measure JSON encoding overhead of message timestamps & null fields at 10k rows",
    ]
    for scen in chat_scenarios:
        specs.append((
            "PHP Backend API" if "React" not in scen and "Android" not in scen else ("Web Frontend" if "React" in scen else "Android (Native Java)"),
            "Chat Polling & Contention", "Load / Stress", scen,
            "Isolated staging DB + seeded messages",
            "1. Run k6 chat_polling_contention.js.\n2. Record p95, RPS, MySQL locks, bandwidth, log growth.",
            "4000ms poll interval",
            "SLA documented; DDL/unpaginated/error_log bottlenecks quantified.",
            "Critical" if "100 concurrent" in scen or "SHOW COLUMNS" in scen else "High",
            "High" if "200" in scen or "500" in scen or "50,000" in scen or "SHOW COLUMNS" in scen else "Medium",
            "Automatable - k6" if "React" not in scen and "Android" not in scen else "Manual / Profiler",
            "Verified 2x SHOW COLUMNS + 4s polling",
        ))

    # 5. Attendance Transaction & Concurrency (28: PERF-127..154)
    att_scenarios = [
        "Measure submit_attendance.php latency for 10 students (10x N+1 SELECT + INSERT)",
        "Measure submit_attendance.php latency for 30 students (standard class)",
        "Measure submit_attendance.php latency for 60 students (large class)",
        "Measure submit_attendance.php latency for 100 students",
        "Measure submit_attendance.php latency for 250 students",
        "Measure submit_attendance.php latency for 500 students (all-school submit)",
        "Measure submit_attendance.php latency for 1,000 students (transaction ceiling)",
        "Measure concurrent attendance submits for 5 different classes simultaneously",
        "Measure concurrent attendance submits for 15 different classes simultaneously",
        "Measure concurrent attendance submits for 30 different classes simultaneously",
        "Measure lock-wait / overwrite behavior: 2 staff submitting same class & date",
        "Measure lock-wait / overwrite behavior: 5 staff submitting same class & date",
        "Measure DELETE FROM attendance full-scan time when class_name is empty (50k rows)",
        "Measure rollback latency when invalid student_id occurs on row 99 of 100",
        "Measure rollback latency when invalid status occurs on last row of 500",
        "Measure get_class_attendance.php latency with 1k / 10k / 100k historical rows",
        "Measure get_attendance_by_date.php latency across 50 classes on one date",
        "Measure get_attendance_summary.php aggregation latency across 10k rows",
        "Measure get_attendance_summary.php aggregation latency across 100k rows",
        "Measure get_student_attendance.php latency for student with 365 daily rows",
        "Measure get_student_attendance.php latency for 100 concurrent student dashboard loads",
        "Measure get_students_for_attendance.php latency at 500 / 2,000 / 5,000 students",
        "Measure MySQL InnoDB row-lock wait metrics during peak morning attendance window",
        "Measure attendance JSON payload size for 500-student roster",
        "Measure transaction duration impact on concurrent read endpoints",
        "Measure deadlocks under interleaved submit_attendance + get_overall_attendance",
        "Verify attendance transaction commits atomically under network drop mid-request",
        "Measure DB disk growth rate for 1,000 students × 220 school days/year",
    ]
    for scen in att_scenarios:
        specs.append((
            "PHP Backend API", "Attendance Transactions", "Load / Concurrency", scen,
            "Isolated staging DB + seeded attendance",
            "1. Execute k6 attendance_transaction.js.\n2. Record p95, locks, deadlocks, rollback time.",
            "Staging class rosters",
            "Transactions complete atomically with zero deadlocks; N+1 bottleneck quantified.",
            "High", "High" if "500" in scen or "1,000" in scen or "lock-wait" in scen or "empty" in scen else "Medium",
            "Automatable - k6",
            "Verified N+1 lookup loop in submit_attendance.php",
        ))

    # 6. File Upload & Download Stress (26: PERF-155..180)
    file_scenarios = [
        "Measure upload_study_material.php latency for 100 KB PDF (1 user)",
        "Measure upload_study_material.php latency for 1 MB PDF (1 user)",
        "Measure upload_study_material.php latency for 5 MB PDF (1 user)",
        "Measure upload_study_material.php latency for 10 MB PDF (1 user)",
        "Measure upload_study_material.php latency for 25 MB PDF (verify post_max_size)",
        "Measure 5 concurrent 1 MB PDF uploads",
        "Measure 10 concurrent 2 MB PDF uploads",
        "Measure 20 concurrent 2 MB PDF uploads",
        "Measure 5 concurrent 10 MB PDF uploads (disk I/O & memory)",
        "Measure Apache PHP memory_limit headroom during large multipart uploads",
        "Measure direct PDF download throughput for 10 concurrent 2 MB downloads",
        "Measure direct PDF download throughput for 25 concurrent 2 MB downloads",
        "Measure direct PDF download throughput for 50 concurrent 2 MB downloads",
        "Measure direct PDF download throughput for 10 concurrent 10 MB downloads",
        "Measure HTTP Range / partial content support for large PDF downloads",
        "Measure get_study_materials.php latency at 100 / 1,000 / 5,000 materials",
        "Measure get_study_materials.php filtered by class_name + subject at 5,000 rows",
        "Measure upload + simultaneous get_study_materials listing consistency",
        "Measure delete_study_material.php race: 2 concurrent deletes on same material_id",
        "Measure download-during-delete race condition handling",
        "Measure upload cleanup/disk space impact of rejected oversized uploads",
        "Measure Android UploadMaterialActivity toByteArray() heap usage for 10 MB PDF",
        "Measure Android UploadMaterialActivity OOM risk for 50 MB PDF (in-memory buffer)",
        "Measure Web StaffMaterialsPage FormData upload progress & cancellation latency",
        "Measure concurrent PDF streaming via Vite dev proxy vs direct Apache",
        "Measure disk space projection for 1,000 PDFs × 5 MB average",
    ]
    for scen in file_scenarios:
        specs.append((
            "Android (Native Java)" if "Android" in scen else ("Web Frontend" if "Web " in scen else "PHP Backend API"),
            "File Upload & Download", "Stress / Volume", scen,
            "Isolated staging server + synthetic PDFs",
            "1. Run k6 file_upload_download.js or client profiler.\n2. Record throughput, RAM, disk I/O, errors.",
            "Synthetic PDFs (0.1–25 MB)",
            "Transfers complete without OOM, timeout, or corruption; limits documented.",
            "High" if "10 MB" in scen or "25 MB" in scen or "OOM" in scen else "Medium",
            "High" if "OOM" in scen or "50 concurrent" in scen else "Medium",
            "Automatable - k6" if "Android" not in scen and "Web " not in scen else "Manual / Profiler",
            "Verified in-memory toByteArray() in UploadMaterialActivity.java",
        ))

    # 7. AI Quiz, Python CLI & Django Proxy Load (30: PERF-181..210)
    quiz_scenarios = [
        "Measure get_quiz.php shell_exec latency for 1 request (Python cold spawn)",
        "Measure get_quiz.php shell_exec CPU saturation at 5 concurrent requests",
        "Measure get_quiz.php shell_exec CPU saturation at 10 concurrent requests",
        "Measure get_quiz.php shell_exec CPU saturation at 20 concurrent requests",
        "Measure quiz_ai.py CSV parsing latency across all 10 subject CSV files",
        "Measure quiz_ai.py memory footprint per spawned Python interpreter",
        "Measure get_quiz_subjects.php latency when Django is healthy (1/10/25 VUs)",
        "Measure get_quiz_subjects.php worker blocking when Django hangs (10s timeout)",
        "Measure get_quiz_subjects.php fast-fail time when Django port 8000 is down",
        "Measure start_quiz.php latency with Django healthy (1/10/25/50 VUs)",
        "Measure start_quiz.php Apache worker exhaustion when Django hangs 10s",
        "Measure start_quiz.php timeout accuracy (CURLOPT_CONNECTTIMEOUT=5, TIMEOUT=10)",
        "Measure submit_quiz.php latency with Django healthy (1/10/25 VUs)",
        "Measure submit_quiz.php blocking window when Django stalls 30s (CURLOPT_TIMEOUT=30)",
        "Measure submit_quiz.php nested cURL failure latency (relative URL bug)",
        "Measure get_latest_quiz_result.php latency at 1k / 10k / 50k quiz_attempts rows",
        "Measure get_latest_quiz_result.php with include_answers=true at 50k rows",
        "Measure save_quiz_result.php write throughput at 20 concurrent submissions",
        "Measure save_quiz_answers.php write throughput (5 rows per attempt × 20 VUs)",
        "Measure simultaneous class quiz start (30 students hitting start_quiz.php)",
        "Measure simultaneous class quiz submit (30 students hitting submit_quiz.php)",
        "Measure mixed AI quiz + chat polling load simultaneously",
        "Measure Apache recovery speed after Django goes down and comes back",
        "Measure Web StudentQuizPlayer transition animation & render latency",
        "Measure Android QuizPlayerActivity ExecutorService background thread handling",
        "Measure Android QuizPlayerActivity memory usage across 10 consecutive quizzes",
        "Measure save_quiz_result + save_quiz_answers combined DB latency",
        "Verify PHP cURL handles are closed reliably (no socket descriptor leaks)",
        "Measure Django quiz endpoint throughput standalone (pending source access)",
        "Measure Django AI/LLM or DB query latency under load (pending source access)",
    ]
    for scen in quiz_scenarios:
        specs.append((
            "Python / Django Bridge" if "Django" in scen or "quiz_ai" in scen else ("Web Frontend" if "Web " in scen else ("Android (Native Java)" if "Android" in scen else "PHP Backend API")),
            "AI Quiz & Proxy Load", "Load / Stress", scen,
            "Staging PHP + Django (when available)",
            "1. Execute k6 quiz_proxy_timeout.js.\n2. Record p95, Apache workers, CPU, socket count.",
            "Physics / Medium",
            "Timeouts bounded cleanly; CPU/worker bottlenecks documented.",
            "High", "High" if "hangs" in scen or "20 concurrent" in scen or "exhaustion" in scen or "30 students" in scen else "Medium",
            "Automatable - k6" if "Django" not in scen and "Web " not in scen and "Android" not in scen else "Manual / Staging Only",
            "Verified shell_exec + 10s/30s blocking cURLs",
        ))

    # 8. Spike, Stress, Soak & Endurance (28: PERF-211..238)
    endurance_scenarios = [
        ("Spike", "Sudden spike: 0 -> 100 VUs in 10s against read-only PHP APIs"),
        ("Spike", "Sudden spike: 0 -> 200 VUs in 10s against ping/dashboard/announcements"),
        ("Spike", "Double-spike recovery: 100 VUs burst, drop to 5, repeat after 30s"),
        ("Spike", "Login burst: 50 users signing in within 5 seconds (morning bell)"),
        ("Spike", "Login burst: 100 users signing in within 10 seconds (bcrypt CPU peak)"),
        ("Stress", "Ramp VUs stepwise (10->250) to find Apache MaxRequestWorkers breaking point"),
        ("Stress", "Ramp VUs stepwise to find MySQL max_connections breaking point"),
        ("Stress", "Identify first endpoint exceeding 5% error rate under sustained ramp"),
        ("Stress", "Identify first endpoint exceeding 2,000ms p95 under sustained ramp"),
        ("Stress", "Measure PHP memory footprint under sustained concurrent JSON serialization"),
        ("Stress", "Measure Windows XAMPP CPU & RAM saturation point on host machine"),
        ("Stress", "Measure Apache keepalive timeout tuning effect under bursts"),
        ("Stress", "Measure response degradation when disk is 90% full (simulated)"),
        ("Stress", "Measure php_errors.log growth rate during 1,000 forced error requests"),
        ("Soak", "30-minute soak at 20 steady VUs (mixed Admin/Staff/Student journey)"),
        ("Soak", "60-minute soak at 25 steady VUs monitoring RAM/handles/DB connections"),
        ("Soak", "Verify zero PHP memory leak drift over 60-min soak"),
        ("Soak", "Verify zero MySQL connection leak / Sleeping thread buildup over 60-min soak"),
        ("Soak", "Verify zero disk exhaustion from logs/temp uploads during soak"),
        ("Soak", "Verify p95 latency at minute 55 matches minute 5 within ±15%"),
        ("Network", "Measure ngrok tunnel latency overhead vs direct LAN HTTP"),
        ("Network", "Measure ngrok free-tier rate limit behavior under 20+ concurrent requests"),
        ("Network", "Measure high-RTT WAN simulation (250ms RTT, 1% packet loss) on API flows"),
        ("Network", "Measure low-bandwidth mobile (1 Mbps down / 512 kbps up) upload/dashboard UX"),
        ("Endurance", "Verify graceful behavior when staging host restarts mid-test"),
        ("Endurance", "Verify log rotation recommendation keeps php_errors.log bounded"),
        ("Endurance", "Measure combined realistic school day workload (Admin+Staff+Students+Chat+Quiz)"),
        ("Endurance", "Document safe capacity envelope (max recommended concurrent users on XAMPP)"),
    ]
    for ttype, scen in endurance_scenarios:
        specs.append((
            "Infrastructure / Stack", "Spike, Stress & Soak", ttype, scen,
            "Isolated staging stack ONLY — never live",
            "1. Configure k6 profile.\n2. Monitor host CPU/RAM/Apache/MySQL.\n3. Capture summary metrics.",
            f"{ttype} profile",
            "Breaking point, leak status, and safe operating ceiling documented cleanly.",
            "High" if ttype in ("Spike", "Soak") else "Medium",
            "High" if "breaking point" in scen or "leak" in scen or "ngrok" in scen else "Medium",
            "Automatable - k6",
            "Never run against production/ngrok",
        ))

    # 9. Web Frontend Performance & Bundle Audit (28: PERF-239..266)
    web_perf_scenarios = [
        "Audit Vite production build total JS/CSS bundle size (track large-chunk warning)",
        "Verify route-level code splitting / lazy-loading opportunity for 26 TSX pages",
        "Measure lucide-react tree-shaking size inside dist/assets/",
        "Measure cold-load First Contentful Paint (FCP) on '/login' (target < 1.8s)",
        "Measure cold-load Largest Contentful Paint (LCP) on '/login' (target < 2.5s)",
        "Measure Cumulative Layout Shift (CLS) on '/login' and dashboards (target < 0.1)",
        "Measure Time to First Byte (TTFB) on SPA index.html",
        "Measure Total Blocking Time (TBT) on '/admin/overview'",
        "Measure Interaction to Next Paint (INP) switching Admin tabs",
        "Measure '/admin/users' DOM render cost with 500 user rows",
        "Measure '/admin/users' DOM render cost with 2,000 user rows",
        "Measure '/admin/users' search typing latency on 2,000 rows",
        "Measure '/staff/attendance' render/toggle latency with 200 students",
        "Measure '/staff/materials' render cost with 500 materials",
        "Measure '/student/materials' search/filter latency on 500 materials",
        "Measure '/student/notifications' merge + dedup CPU time on 1,000 items",
        "Measure CommunityChatPage JS heap growth after 30 min of 4s polling",
        "Measure CommunityChatPage smooth-scroll jank with 500 DOM message nodes",
        "Verify AbortController prevents wasted network/CPU during rapid route clicks",
        "Verify Axios 30s timeout surfaces responsive error without freezing UI",
        "Measure Lighthouse Performance score on '/login' (desktop >= 90)",
        "Measure Lighthouse Performance score on '/login' (mobile >= 75)",
        "Measure Lighthouse Accessibility & Best Practices baseline scores",
        "Measure warm-cache repeat visit load speed (browser HTTP cache)",
        "Verify CSS bundle size produced by Tailwind CSS v4 Vite plugin",
        "Measure React StrictMode dev vs prod double-fetch overhead",
        "Verify favicon/fonts/SVG assets load without blocking initial paint",
        "Measure browser memory cleanup after 20 login/logout cycles",
    ]
    for scen in web_perf_scenarios:
        specs.append((
            "Web Frontend", "Web Performance & Bundle", "Client Perf", scen,
            "Production Vite build (dist/) on local preview",
            "1. Run Lighthouse / Playwright Performance trace.\n2. Record metric.",
            "Chromium desktop/mobile",
            "Meets Core Web Vitals targets or logs optimization backlog item.",
            "High" if "LCP" in scen or "bundle" in scen or "heap" in scen else "Medium",
            "Medium",
            "Automatable - Lighthouse/PW",
            "README documents existing Vite large-chunk warning",
        ))

    # 10. Android Client Performance & Stability (20: PERF-267..286)
    mob_perf_scenarios = [
        "Measure Android cold-start time to SplashActivity first frame (< 1.5s)",
        "Measure Android warm-start resume time (< 500ms)",
        "Measure Splash -> Login transition frame time (target < 16ms/frame)",
        "Measure AdminDashboardActivity inflation & 4-KPI render latency",
        "Measure ManageUsersActivity RecyclerView scroll FPS on 500 items",
        "Measure FeeManagementActivity RecyclerView scroll FPS on 500 items",
        "Measure EventsHolidaysActivity scroll smoothness on 300 items",
        "Measure AnnouncementsActivity scroll smoothness on 300 items",
        "Measure StaffAttendanceActivity scroll & toggle latency on 200 students",
        "Measure CommunityChatActivity memory & GC churn during 15-min polling",
        "Measure OkHttp retryOnConnectionFailure(true) retry behavior on flaky link",
        "Measure HttpLoggingInterceptor.BODY CPU/logcat overhead vs Level.NONE",
        "Measure ProgressDialog UI blocking impact on slow 3G responses",
        "Measure Student/Staff battery drain estimate over 30 min of 4s polling",
        "Measure QuizPlayerActivity animation jank during start->question transition",
        "Measure peak RAM / PSS footprint across full Admin/Staff/Student session",
        "Measure APK download/install size (debug vs release)",
        "Measure network bytes consumed by 1 hour of active Learnify usage",
        "Verify zero ANR (Application Not Responding) events during slow API calls",
        "Verify strict-mode main-thread disk/network checks flag zero blocking calls",
    ]
    for scen in mob_perf_scenarios:
        specs.append((
            "Android (Native Java)", "Mobile Performance", "Client Perf", scen,
            "Physical device or AVD (once provisioned)",
            "1. Profile with Android Studio Profiler / Macrobenchmark.\n2. Record metric.",
            "Android API 36",
            "Smooth 60 FPS UI, bounded memory, zero ANR.",
            "High" if "cold-start" in scen or "ANR" in scen or "BODY" in scen else "Medium",
            "Medium",
            "Manual / Profiler",
            "No AVD currently configured",
        ))

    # 11. Database Query Plans & Recovery / Degradation (14: PERF-287..300)
    db_scenarios = [
        "Run EXPLAIN on users lookup by email (login.php) — verify index usage",
        "Run EXPLAIN on users filter by role (get_users.php, get_total_*) — check index",
        "Run EXPLAIN on users filter by class_name (get_students_for_attendance.php)",
        "Run EXPLAIN on attendance filter by class_name + attendance_date",
        "Run EXPLAIN on attendance filter by student_id (get_student_attendance.php)",
        "Run EXPLAIN on community_messages OR filter (recipient_role/recipient_id/sender_id)",
        "Run EXPLAIN on study_materials filter by class_name + subject",
        "Run EXPLAIN on announcements filter by send_to / created_at",
        "Run EXPLAIN on quiz_attempts ORDER BY id DESC LIMIT 1 by student_id",
        "Run EXPLAIN on fees filter by status",
        "Run EXPLAIN on subjects lookup by class_name",
        "Measure MySQL-stopped graceful degradation response time on PHP API",
        "Measure post-spike recovery time (return to baseline p95 after 200 VU burst)",
        "Document index & caching recommendations summary from staging EXPLAIN results",
    ]
    for scen in db_scenarios:
        specs.append((
            "MySQL Database", "DB Query Plans & Recovery", "DB / Resilience", scen,
            "Isolated staging DB replica (read-only EXPLAIN)",
            "1. Execute EXPLAIN (no writes) or simulate service recovery on staging.\n2. Record rows examined & scan type.",
            "Staging schema",
            "No avoidable full table scans on hot paths; recovery < 30s post-spike.",
            "High", "High" if "OR filter" in scen or "email" in scen or "attendance_date" in scen else "Medium",
            "Manual / Staging Only",
            "Never run against live DB",
        ))

    if len(specs) != 300:
        raise ValueError(f"Expected 300 performance cases, got {len(specs)}")
    return [_row(i + 1, *s) for i, s in enumerate(specs)]
