"""Canonical 300 unique Website test cases (WEB-001 to WEB-300).

Grounded in verified c:\\xampp\\htdocs\\Learnify\\learnify-web\\ (React 19, Vite 8,
TypeScript 7, Tailwind CSS 4, React Router 7, Axios, 26 TSX pages, 21 services).
"""

from __future__ import annotations

DEFAULT_STATUS = "Not Executed"


def _row(
    idx: int,
    module: str,
    t_type: str,
    scenario: str,
    pre: str,
    steps: str,
    data: str,
    expected: str,
    priority: str = "High",
    severity: str = "High",
    auto: str = "Automatable - Playwright",
    remarks: str = "",
) -> dict[str, str]:
    return {
        "Test Case ID": f"WEB-{idx:03d}",
        "Platform": "Web (React + Vite + TS)",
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


def _pack(specs: list[tuple], expected_count: int) -> list[dict[str, str]]:
    if len(specs) != expected_count:
        raise ValueError(f"Expected {expected_count} web cases, got {len(specs)}")
    return [_row(i + 1, *s) for i, s in enumerate(specs)]


def build_web_cases() -> list[dict[str, str]]:
    specs: list[tuple] = []

    # 1. Routing, Auth Guards & Session (14: WEB-001..014)
    specs.extend([
        ("Routing & Session", "Smoke", "Verify '/' redirects unauthenticated visitor to '/login'", "localStorage empty", "1. Open '/'.\n2. Check final URL.", "No session", "Browser redirects to '/login' cleanly.", "Critical", "Critical", "Automatable - Playwright", ""),
        ("Routing & Session", "Functional", "Verify '/' redirects signed-in Admin to '/admin/overview'", "Valid Admin session in localStorage", "1. Open '/'.", "role='Admin', user_id=9001", "Redirects to '/admin/overview'.", "Critical", "High", "Automatable - Playwright", ""),
        ("Routing & Session", "Functional", "Verify '/' redirects signed-in Staff to '/staff/overview'", "Valid Staff session in localStorage", "1. Open '/'.", "role='Staff', user_id=9101", "Redirects to '/staff/overview'.", "Critical", "High", "Automatable - Playwright", ""),
        ("Routing & Session", "Functional", "Verify '/' redirects signed-in Student to '/student/overview'", "Valid Student session in localStorage", "1. Open '/'.", "role='Student', user_id=9201", "Redirects to '/student/overview'.", "Critical", "High", "Automatable - Playwright", ""),
        ("Routing & Session", "Navigation", "Verify visiting '/login' while signed in redirects to role overview", "Valid Student session", "1. Navigate directly to '/login'.", "role='Student'", "Redirects back to '/student/overview'.", "High", "Medium", "Automatable - Playwright", ""),
        ("Routing & Session", "Navigation", "Verify unknown route '*' redirects to '/' then login or overview", "Unauthenticated", "1. Navigate to '/nonexistent/page'.", "Bad URL", "No 404 crash; lands on '/login'.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Routing & Session", "Security", "Verify unauthenticated access to '/admin/users' redirects to '/login' preserving state", "localStorage empty", "1. Open '/admin/users'.", "Deep link", "Redirects to '/login' with location.state.from='/admin/users'.", "Critical", "High", "Automatable - Playwright", ""),
        ("Routing & Session", "Security", "Verify Student visiting '/admin/overview' redirects to '/student/overview'", "Student session active", "1. Navigate to '/admin/overview'.", "Cross-role URL", "ProtectedRoute redirects to '/student/overview'.", "Critical", "High", "Automatable - Playwright", ""),
        ("Routing & Session", "Security", "Verify Staff visiting '/student/quiz' redirects to '/staff/overview'", "Staff session active", "1. Navigate to '/student/quiz'.", "Cross-role URL", "ProtectedRoute redirects to '/staff/overview'.", "High", "High", "Automatable - Playwright", ""),
        ("Routing & Session", "Navigation", "Verify invalid role segment '/super/overview' redirects safely", "Any session", "1. Open '/super/overview'.", "Invalid role", "normalizeRole returns null; redirects to '/'.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Routing & Session", "Navigation", "Verify unknown page '/admin/unknown' redirects to '/admin/overview'", "Admin session active", "1. Open '/admin/unknown'.", "Invalid page slug", "RoleWorkspace redirects to '/admin/overview'.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Routing & Session", "Negative", "Verify corrupted JSON in localStorage('learnify_session') shows notice banner", "Corrupt value '{bad-json'", "1. Seed localStorage.\n2. Open '/login'.", "'{bad-json'", "Gracefully recovers; displays amber role='status' notice.", "High", "Medium", "Automatable - Playwright", ""),
        ("Routing & Session", "Negative", "Verify user_id=0 or negative in localStorage triggers invalid session notice", "Seed user_id: -5", "1. Open '/login'.", "user_id: -5", "Session rejected; notice asks user to sign in again.", "High", "Medium", "Automatable - Playwright", ""),
        ("Routing & Session", "Functional", "Verify signOut clears localStorage key 'learnify_session'", "Signed in as any role", "1. Click Sign Out.\n2. Inspect localStorage.", "Key: learnify_session", "Key removed; browser redirects to '/login'.", "Critical", "High", "Automatable - Playwright", ""),
    ])

    # 2. Login & Reset Password Notice (20: WEB-015..034)
    specs.extend([
        ("Login & Recovery", "UI", "Verify LoginPage renders email, password, role selector, and Sign in button", "On '/login'", "1. Inspect form elements.", "N/A", "All controls visible with linked labels.", "Critical", "High", "Automatable - Playwright", ""),
        ("Login & Recovery", "UI", "Verify Student role button is selected by default (aria-pressed=true)", "Fresh '/login'", "1. Check aria-pressed on 3 role buttons.", "Default: Student", "Student has aria-pressed='true'; Admin/Staff are 'false'.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Login & Recovery", "Functional", "Verify clicking Administrator and Staff role toggles aria-pressed", "On '/login'", "1. Click Administrator.\n2. Click Staff.", "Role buttons", "Only active role has aria-pressed='true' and active ring.", "High", "Medium", "Automatable - Playwright", ""),
        ("Login & Recovery", "UI", "Verify password visibility toggle switches input type password/text", "On '/login'", "1. Type password.\n2. Click 'Show password'.\n3. Click 'Hide password'.", "sample_pass", "Type flips password -> text -> password; aria-label updates.", "High", "Medium", "Automatable - Playwright", ""),
        ("Login & Recovery", "Validation", "Verify HTML5 required attribute blocks empty form submission", "On '/login'", "1. Click Sign in with blank fields.", "Blank", "Browser blocks submission; no POST /api/login.php sent.", "High", "Medium", "Automatable - Playwright", ""),
        ("Login & Recovery", "Validation", "Verify invalid email format triggers browser type=email validation", "On '/login'", "1. Enter 'invalid-email'.\n2. Click Sign in.", "invalid-email", "Form invalid; no API request sent.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Login & Recovery", "Functional", "Verify email input is trimmed before calling /api/login.php", "Mock /api/login.php", "1. Enter '  qa.student@example.test  ' + password.\n2. Submit.", "Padded email", "POST body email equals 'qa.student@example.test'.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Login & Recovery", "UI", "Verify Submit button shows spinner and disables during login request", "Delayed mock login", "1. Submit form.\n2. Inspect button state.", "Delay: 1s", "Button disabled with 'Signing in…' label.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Login & Recovery", "Functional", "Verify valid Admin login persists session and opens '/admin/overview'", "Mock login status=true, role=Admin", "1. Pick Admin.\n2. Submit.", "user_id=9001", "localStorage saved; URL '/admin/overview'.", "Critical", "Critical", "Automatable - Playwright", ""),
        ("Login & Recovery", "Functional", "Verify valid Staff login opens '/staff/overview'", "Mock login role=Staff", "1. Pick Staff.\n2. Submit.", "user_id=9101", "URL '/staff/overview'.", "Critical", "Critical", "Automatable - Playwright", ""),
        ("Login & Recovery", "Functional", "Verify valid Student login opens '/student/overview'", "Mock login role=Student", "1. Pick Student.\n2. Submit.", "user_id=9201", "URL '/student/overview'.", "Critical", "Critical", "Automatable - Playwright", ""),
        ("Login & Recovery", "Navigation", "Verify login honors safe deep-link location.state.from for matching role", "Redirected from '/admin/users'", "1. Log in as Admin.", "from='/admin/users'", "Navigates directly to '/admin/users'.", "High", "Medium", "Automatable - Playwright", ""),
        ("Login & Recovery", "Security", "Verify login ignores cross-role location.state.from destination", "Redirected from '/admin/users'", "1. Log in as Student.", "from='/admin/users'", "Ignores /admin/users and lands on '/student/overview'.", "High", "High", "Automatable - Playwright", ""),
        ("Login & Recovery", "Negative", "Verify login status=false renders role='alert' error message", "Mock returns status=false", "1. Submit form.", "Invalid credentials", "Rose alert box renders message; stays on '/login'.", "High", "High", "Automatable - Playwright", ""),
        ("Login & Recovery", "Negative", "Verify returned role mismatch throws explicit error and blocks login", "Picked Admin; mock returns Student", "1. Submit form.", "Mismatch", "Alert reads role did not match; localStorage untouched.", "High", "High", "Automatable - Playwright", ""),
        ("Login & Recovery", "Negative", "Verify invalid login payload (missing user_id) rejected cleanly", "Mock returns status=true, user_id='bad'", "1. Submit form.", "user_id='bad'", "Error alert shown; session not persisted.", "High", "High", "Automatable - Playwright", ""),
        ("Login & Recovery", "Negative", "Verify network timeout or HTTP 500 surfaces readable alert", "Mock aborts / 500", "1. Submit form.", "HTTP 500", "Spinner stops; button re-enables; alert displayed.", "High", "Medium", "Automatable - Playwright", ""),
        ("Login & Recovery", "Navigation", "Verify 'Forgot password?' link opens '/reset-password'", "On '/login'", "1. Click 'Forgot password?'.", "N/A", "URL navigates to '/reset-password'.", "High", "Medium", "Automatable - Playwright", ""),
        ("Login & Recovery", "Security", "Verify ResetPasswordPage intentionally blocks insecure email-only reset", "On '/reset-password'", "1. Inspect page text and inputs.", "No form inputs", "Shows 'Password reset unavailable' warning; zero reset inputs or POST calls.", "Critical", "High", "Automatable - Playwright", "Intentional security control vs Android"),
        ("Login & Recovery", "Navigation", "Verify 'Back to sign in' on ResetPasswordPage returns to '/login'", "On '/reset-password'", "1. Click 'Back to sign in'.", "N/A", "Returns to '/login'.", "Medium", "Low", "Automatable - Playwright", ""),
    ])

    # 3. AppShell, Navigation, Responsive & A11y (14: WEB-035..048)
    specs.extend([
        ("AppShell & Navigation", "UI", "Verify Admin sidebar displays exactly 6 configured navigation links", "Admin logged in", "1. Count nav items in AppShell.", "Overview, Users, Announcements, Events, Fees, Profile", "All 6 links visible and clickable.", "High", "Medium", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "UI", "Verify Staff sidebar displays exactly 6 configured navigation links", "Staff logged in", "1. Count nav items in AppShell.", "Overview, Attendance, Materials, Notifications, Messages, Profile", "All 6 links visible and clickable.", "High", "Medium", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "UI", "Verify Student sidebar displays exactly 8 configured navigation links", "Student logged in", "1. Count nav items in AppShell.", "8 Student routes", "All 8 links visible and clickable.", "High", "Medium", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "UI", "Verify active sidebar route receives distinct active styling", "On '/admin/users'", "1. Inspect active nav item class/aria-current.", "Users route", "Only Users nav link marked active.", "Medium", "Low", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Responsive", "Verify desktop viewport (1440x900) renders persistent sidebar", "1440x900", "1. Open '/admin/overview'.", "1440x900", "Sidebar visible without horizontal overflow.", "High", "Medium", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Responsive", "Verify tablet viewport (768x1024) collapses or reflows layout cleanly", "768x1024", "1. Open '/staff/overview'.", "768x1024", "No overlapping text or clipped cards.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Responsive", "Verify mobile viewport (390x844) menu opens/closes cleanly", "390x844", "1. Open mobile nav toggle.\n2. Pick a link.", "390x844", "Drawer opens, navigates, and closes without horizontal scroll.", "High", "High", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Accessibility", "Verify Tab order traverses login and AppShell controls logically", "Keyboard only", "1. Press Tab repeatedly on '/login' and '/admin/overview'.", "Keyboard", "Visible focus ring on every interactive control; no focus trap.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Accessibility", "Verify Brand component and decorative icons set aria-hidden correctly", "On '/login'", "1. Inspect SVG accessibility attributes.", "SVGs", "Decorative icons hidden from screen readers.", "Low", "Low", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Accessibility", "Verify heading hierarchy has one clear h1 per role page", "Visit overview pages", "1. Check h1 count on Admin/Staff/Student pages.", "h1 count", "Exactly one semantic h1 per view.", "Medium", "Low", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Accessibility", "Verify alert banners use role='alert' and loading text uses role='status'", "Trigger error & loading", "1. Inspect ARIA roles.", "ARIA", "Screen readers announce status/alerts properly.", "Medium", "Low", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "UI", "Verify EmptyState component renders cleanly when list endpoints return []", "Mock empty array", "1. Open Users/Events/Announcements.", "[]", "Helpful empty state shown instead of blank page.", "Medium", "Low", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Functional", "Verify browser Back/Forward history moves cleanly between role pages", "Navigate Overview -> Users -> Fees", "1. Press browser Back twice then Forward.", "History stack", "Each page renders correct data and active nav link.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("AppShell & Navigation", "Reliability", "Verify zero uncaught console errors or pageerrors during primary navigation", "Mocked valid responses", "1. Click through all Admin/Staff/Student links.", "Console listener", "Zero console.error or uncaught pageerror events.", "High", "High", "Automatable - Playwright", ""),
    ])

    # 4. Admin Overview (14: WEB-049..062)
    specs.extend([
        ("Admin Overview", "Smoke", "Verify AdminHomePage displays 4 KPI StatCards", "Admin logged in; 7 mocks OK", "1. Open '/admin/overview'.", "Counts + Attendance", "Total students, Staff members, Upcoming events, Attendance render values.", "Critical", "High", "Automatable - Playwright", ""),
        ("Admin Overview", "API", "Verify AdminHomePage dispatches all 7 dashboard API calls", "Intercept network", "1. Load '/admin/overview'.", "7 endpoints", "get_total_students, get_total_staff, get_total_events, get_overall_attendance, get_users, get_announcements, get_events called.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Overview", "UI", "Verify recent announcements section displays latest records", "Mock 5 announcements", "1. Open '/admin/overview'.", "5 records", "Announcements summary renders titles cleanly.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Overview", "UI", "Verify upcoming events section displays event dates and types", "Mock 4 events", "1. Open '/admin/overview'.", "Events + Holidays", "Events list renders title, date, and type.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Overview", "Negative", "Verify partial failure of get_total_students preserves other KPIs", "Only students endpoint returns 500", "1. Load '/admin/overview'.", "HTTP 500", "Error/fallback shown gracefully; other 3 cards still display data.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Overview", "Negative", "Verify invalid non-array get_users response triggers validation error", "Mock returns {success:true, users:'bad'}", "1. Load '/admin/overview'.", "users:'bad'", "Service throws 'get_users.php returned an invalid users list.' handled cleanly.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Overview", "Negative", "Verify invalid non-array get_announcements response handled", "Mock returns {success:true, announcements:null}", "1. Load '/admin/overview'.", "announcements:null", "UI handles error without white-screen crash.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Overview", "Negative", "Verify invalid non-array get_events response handled", "Mock returns {success:true, events:{}}", "1. Load '/admin/overview'.", "events:{}", "UI handles error gracefully.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Overview", "UI", "Verify loading state renders smoothly before parallel promises settle", "Delayed mocks (800ms)", "1. Open '/admin/overview'.", "Delay: 800ms", "Loading indicators display and clear cleanly.", "Low", "Low", "Automatable - Playwright", ""),
        ("Admin Overview", "Navigation", "Verify quick navigation links route to Users, Announcements, Events, Fees", "AdminHomePage loaded", "1. Click each link.", "4 targets", "Navigates to matching Admin page.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Overview", "Negative", "Verify HTTP 500 on get_overall_attendance degrades Attendance card safely", "Mock 500", "1. Open '/admin/overview'.", "HTTP 500", "Card shows safe fallback; no unhandled rejection.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Overview", "UI", "Verify 0 students / 0 staff / 0 events render '0' accurately", "Mock counts=0", "1. Open '/admin/overview'.", "All zeros", "Displays '0' (not blank or 'NaN').", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Overview", "Functional", "Verify AbortController cancels in-flight dashboard calls on unmount", "Slow mocks", "1. Open '/admin/overview'.\n2. Immediately click Profile.", "Fast nav", "Aborted requests do not trigger state errors or warnings.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Overview", "Responsive", "Verify 4 KPI cards stack cleanly on 390px mobile width", "390x844", "1. Open '/admin/overview'.", "390x844", "Grid stacks without horizontal scroll.", "Medium", "Low", "Automatable - Playwright", ""),
    ])

    # 5. Admin Users CRUD (28: WEB-063..090)
    specs.extend([
        ("Admin Users", "Functional", "Verify AdminUsersPage loads directory via POST /api/get_users.php", "Mock 6 users", "1. Open '/admin/users'.", "Admin/Staff/Student rows", "Directory renders all 6 rows cleanly.", "Critical", "High", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify role filter narrows directory to Students only", "Mixed users", "1. Select Student filter.", "Role: Student", "Only Student rows displayed.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify role filter narrows directory to Staff only", "Mixed users", "1. Select Staff filter.", "Role: Staff", "Only Staff rows displayed.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify search filters users by full name or email", "Mixed users", "1. Type 'alpha' in search.", "Query: 'alpha'", "Matching user rows only; clear restores all.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify empty search result displays empty state message", "Mixed users", "1. Type 'zzzz-nomatch'.", "No match", "Shows clear no-results state.", "Low", "Low", "Automatable - Playwright", ""),
        ("Admin Users", "Negative", "Verify empty user array renders empty directory cleanly", "Mock users=[]", "1. Open '/admin/users'.", "[]", "No crash; empty state shown.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Users", "Negative", "Verify get_users HTTP 500 displays error alert and retry", "Mock 500", "1. Open '/admin/users'.", "HTTP 500", "Error alert visible; Retry re-fetches.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify opening Create User form resets fields cleanly", "AdminUsersPage open", "1. Click Add User.\n2. Type partial name.\n3. Cancel and reopen.", "Reset check", "Form fields reset to blank defaults.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify selecting Student role requires class_name field", "Create form open", "1. Select Student.\n2. Check visible role-specific input.", "Student", "class_name input shown; subject hidden/not required.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify selecting Staff role requires subject field", "Create form open", "1. Select Staff.\n2. Check visible role-specific input.", "Staff", "subject input shown; class_name hidden/not required.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Users", "Validation", "Verify create user blocked when required fields missing", "Create form open", "1. Submit blank form.", "Blank", "Inline/browser validation prevents POST /api/add_user.php.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Users", "Validation", "Verify create user validates email format", "Create form open", "1. Enter 'bad-email'.\n2. Submit.", "bad-email", "Rejected before API call.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "Validation", "Verify create user validates password confirmation mismatch", "Create form open", "1. Enter mismatching password/confirm.\n2. Submit.", "pwd != confirm", "Shows error; no POST sent.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Users", "Functional", "Verify creating a valid Student sends POST /api/add_user.php and refreshes", "Mock add_user success", "1. Fill Student form.\n2. Submit.", "qa.stu.web@example.test", "POST payload verified; success banner shown; list refreshes.", "Critical", "High", "Automatable - Playwright", "Intercepted unless staging"),
        ("Admin Users", "Functional", "Verify creating a valid Staff sends POST /api/add_user.php and refreshes", "Mock add_user success", "1. Fill Staff form.\n2. Submit.", "qa.stf.web@example.test", "POST payload has subject; success banner; list refreshes.", "Critical", "High", "Automatable - Playwright", ""),
        ("Admin Users", "Negative", "Verify add_user success=false displays server message without clearing form", "Mock success=false", "1. Submit user.", "Duplicate email", "Error message shown; entered fields preserved for correction.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "Negative", "Verify add_user HTTP 500 surfaces readable error", "Mock 500", "1. Submit user.", "HTTP 500", "Button re-enables; error alert displayed.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify opening Edit form pre-populates full_name, email, and phone", "Users loaded", "1. Click Edit on QA Student Alpha.", "id=9201", "Modal/form populates exact current values.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Users", "Functional", "Verify saving Edit sends POST /api/update_user.php with id/name/email/phone", "Mock update_user success", "1. Update phone to '5550199999'.\n2. Save.", "id=9201", "POST payload matches AdminUserUpdate contract; list refreshes.", "Critical", "High", "Automatable - Playwright", ""),
        ("Admin Users", "Validation", "Verify Edit blocks empty full_name or email", "Edit open", "1. Clear email.\n2. Save.", "email=''", "Blocked before API call.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "Negative", "Verify Edit failure keeps form open with server error", "Mock success=false", "1. Save edit.", "success: false", "Form stays open; error shown.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify Edit Cancel discards unsaved modifications", "Edit open", "1. Change name.\n2. Click Cancel.", "Discarded draft", "Table retains original name; no POST fired.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Users", "Functional", "Verify Delete action asks confirmation and Cancel aborts", "Users loaded", "1. Click Delete on user.\n2. Click Cancel.", "id=9202", "No POST /api/delete_user.php dispatched; row remains.", "Critical", "High", "Automatable - Playwright", ""),
        ("Admin Users", "Functional", "Verify confirming Delete sends POST /api/delete_user.php {id} and refreshes", "Mock delete_user success", "1. Click Delete -> Confirm.", "id=9202", "POST body is {id:9202}; success message; row removed after refresh.", "Critical", "High", "Automatable - Playwright", ""),
        ("Admin Users", "Negative", "Verify Delete failure shows error banner and retains row", "Mock success=false / 500", "1. Confirm delete.", "HTTP 500", "Row remains; error displayed.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify null optional fields (phone/gender/class/subject) render cleanly", "User with nulls", "1. Open '/admin/users'.", "null fields", "No 'null' or 'undefined' strings visible.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Users", "UI", "Verify refresh button reloads directory from backend", "Users loaded", "1. Click Refresh.", "GET/POST count +1", "Fresh request fires and updates rows.", "Low", "Low", "Automatable - Playwright", ""),
        ("Admin Users", "Responsive", "Verify user table scrolls horizontally or adapts on 390px viewport", "390x844", "1. Open '/admin/users'.", "390x844", "No broken page layout; actions remain reachable.", "Medium", "Medium", "Automatable - Playwright", ""),
    ])

    # 6. Admin Announcements (18: WEB-091..108)
    specs.extend([
        ("Admin Announcements", "Functional", "Verify AdminAnnouncementsPage loads list via get_announcements.php", "Mock 3 items", "1. Open '/admin/announcements'.", "Student/Staff/Both", "All 3 announcements displayed with audience badges.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Announcements", "UI", "Verify empty list renders empty state", "Mock []", "1. Open page.", "[]", "Clear empty-state text shown.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Announcements", "Negative", "Verify invalid list payload shows error message", "Mock announcements:'bad'", "1. Open page.", "Invalid JSON shape", "Error alert displayed cleanly.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "Negative", "Verify HTTP 500 shows error and retry option", "Mock 500", "1. Open page.", "HTTP 500", "Alert visible; Retry triggers reload.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "Validation", "Verify empty title blocks submission", "Form open", "1. Fill message only.\n2. Submit.", "title=''", "No POST /api/add_announcement.php sent.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "Validation", "Verify empty message blocks submission", "Form open", "1. Fill title only.\n2. Submit.", "message=''", "No POST sent.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "Functional", "Verify creating immediate announcement sends is_scheduled=0", "Mock success", "1. Fill title/message; pick 'Both'.\n2. Submit.", "is_scheduled=0", "POST body matches contract; list refreshes.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Announcements", "Functional", "Verify creating announcement targeted to 'Student'", "Mock success", "1. Select Student.\n2. Submit.", "send_to='Student'", "POST includes send_to='Student'.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "Functional", "Verify creating announcement targeted to 'Staff'", "Mock success", "1. Select Staff.\n2. Submit.", "send_to='Staff'", "POST includes send_to='Staff'.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "UI", "Verify enabling schedule toggle shows date/time input", "Form open", "1. Enable schedule checkbox/toggle.", "Schedule ON", "Date/time input becomes visible and required.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "Validation", "Verify scheduled submission requires valid scheduled_at value", "Schedule ON", "1. Leave date/time blank.\n2. Submit.", "scheduled_at=''", "Blocked with validation feedback.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "Functional", "Verify scheduled announcement sends is_scheduled=1 and formatted timestamp", "Mock success", "1. Pick future date/time.\n2. Submit.", "2027-01-10 09:30:00", "POST body has is_scheduled=1 and scheduled_at.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Announcements", "Negative", "Verify server success=false displays error and keeps draft", "Mock success=false", "1. Submit.", "success: false", "Error alert shown; inputs preserved.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "Negative", "Verify HTTP 500 during submit re-enables button", "Mock 500", "1. Submit.", "HTTP 500", "Submit button re-enabled; alert shown.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "UI", "Verify submit button disables during in-flight request", "Delayed mock", "1. Click Submit.", "Delay: 1s", "Prevents double-posting.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Announcements", "UI", "Verify long multi-line announcement text wraps cleanly", "500-char message", "1. Render list.", "Long body", "Text wraps with no horizontal overflow.", "Low", "Low", "Automatable - Playwright", ""),
        ("Admin Announcements", "UI", "Verify scheduled badge displays on rows with is_scheduled=1", "Mixed rows", "1. Load list.", "is_scheduled=1", "Scheduled entry clearly labeled with timestamp.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Announcements", "Security", "Verify HTML/script tags inside announcement body render as literal text", "Mock '<script>alert(1)</script>'", "1. Open page.", "XSS probe", "React escapes output; no script execution.", "Critical", "High", "Automatable - Playwright", ""),
    ])

    # 7. Admin Events & Holidays (16: WEB-109..124)
    specs.extend([
        ("Admin Events & Holidays", "Functional", "Verify AdminEventsPage loads records via get_events.php", "Mock Event + Holiday", "1. Open '/admin/events'.", "2 rows", "Both records display title, description, date, type.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "UI", "Verify Event and Holiday rows render distinct visual badges", "Mixed types", "1. Inspect badge text/style.", "Event vs Holiday", "Clear distinction between Event and Holiday.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "UI", "Verify empty list shows clean empty state", "Mock []", "1. Open '/admin/events'.", "[]", "Empty state shown.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Negative", "Verify invalid events payload shows validation error", "Mock events:'bad'", "1. Open page.", "Invalid shape", "Error alert displayed cleanly.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Negative", "Verify get_events HTTP 500 surfaces alert with Retry", "Mock 500", "1. Open page.", "HTTP 500", "Alert visible; Retry reloads.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Validation", "Verify add event blocked when title empty", "Form open", "1. Fill date only.\n2. Submit.", "title=''", "No POST /api/add_event.php sent.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Validation", "Verify add event blocked when event_date empty", "Form open", "1. Fill title only.\n2. Submit.", "event_date=''", "No POST sent.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Functional", "Verify creating Event sends type='Event' and refreshes list", "Mock success", "1. Fill Event form.\n2. Submit.", "type='Event'", "POST verified; list refreshes with new event.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Functional", "Verify creating Holiday sends type='Holiday' and refreshes list", "Mock success", "1. Fill Holiday form.\n2. Submit.", "type='Holiday'", "POST verified; list refreshes.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Functional", "Verify optional description blank succeeds", "Mock success", "1. Submit without description.", "description=''", "POST succeeds cleanly.", "Low", "Low", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "UI", "Verify created_by uses signed-in Admin session userId (not hardcoded 1)", "Admin userId=9001", "1. Submit event.\n2. Inspect POST body.", "created_by=9001", "Payload reflects real session userId.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Negative", "Verify server success=false keeps form open with message", "Mock success=false", "1. Submit.", "success: false", "Error displayed; draft kept.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Negative", "Verify network error re-enables submit button", "Mock aborts", "1. Submit.", "Network error", "Button re-enabled; error shown.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "UI", "Verify duplicate click blocked while submitting", "Delayed mock", "1. Double-click Submit.", "Delay: 1s", "Only 1 POST sent.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "UI", "Verify filter/search narrows events list accurately (if present)", "5 mixed events", "1. Filter by Holiday / keyword.", "Holiday", "Displays matching rows only.", "Low", "Low", "Automatable - Playwright", ""),
        ("Admin Events & Holidays", "Security", "Verify HTML tags inside event title/description render escaped", "XSS string", "1. Render event.", "<img onerror=...>", "No script executes; literal text shown.", "High", "High", "Automatable - Playwright", ""),
    ])

    # 8. Admin Fees (16: WEB-125..140)
    specs.extend([
        ("Admin Fees", "Functional", "Verify AdminFeesPage loads fee records via get_fees.php", "Mock Paid + Pending", "1. Open '/admin/fees'.", "2 rows", "Displays student name, total, pending, status.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Fees", "Functional", "Verify status filter requests Paid records", "AdminFeesPage open", "1. Select Paid filter.", "status='Paid'", "Displays Paid fee rows only.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "Functional", "Verify status filter requests Pending records", "AdminFeesPage open", "1. Select Pending filter.", "status='Pending'", "Displays Pending fee rows only.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "UI", "Verify empty fees list renders empty state", "Mock []", "1. Open page.", "[]", "Clear empty-state text shown.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Fees", "Negative", "Verify invalid fees payload handled gracefully", "Mock fees:'bad'", "1. Open page.", "Invalid shape", "Error alert shown.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "Negative", "Verify HTTP 500 displays error with Retry", "Mock 500", "1. Open page.", "HTTP 500", "Alert shown; Retry works.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "Validation", "Verify add fee blocked when student name missing", "Form open", "1. Fill amounts only.\n2. Submit.", "name=''", "Blocked before POST.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "Validation", "Verify add fee rejects non-numeric total/pending values", "Form open", "1. Type 'abc'.\n2. Submit.", "abc", "Blocked client-side.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "Validation", "Verify add fee rejects negative amounts", "Form open", "1. Enter -100.\n2. Submit.", "-100", "Rejected or documented if allowed by API.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Fees", "Validation", "Verify pending > total warning/validation behavior", "Form open", "1. Enter total=1000, pending=5000.", "pending > total", "Shows validation error or documents contract gap.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "Functional", "Verify valid fee submission posts to add_fee.php and refreshes", "Mock success", "1. Fill valid fee.\n2. Submit.", "15000 / 5000", "POST verified; list refreshes.", "Critical", "High", "Automatable - Playwright", ""),
        ("Admin Fees", "Functional", "Verify adding Paid fee (pending=0) displays Paid status", "Mock success", "1. Enter total=10000, pending=0.\n2. Submit.", "pending=0", "List renders Paid badge.", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "Negative", "Verify server failure preserves form inputs and shows error", "Mock success=false", "1. Submit fee.", "success: false", "Error displayed; draft kept.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "Negative", "Verify HTTP 500 on add_fee re-enables button", "Mock 500", "1. Submit fee.", "HTTP 500", "Button re-enabled; error alert visible.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Fees", "UI", "Verify no Edit/Pay/Delete buttons are exposed (matching backend)", "Fees loaded", "1. Inspect row actions.", "Backend read+create only", "UI matches documented API limitation (no pay/update/delete endpoints).", "Medium", "Low", "Automatable - Playwright", "Documented in learnify-web README"),
        ("Admin Fees", "Responsive", "Verify fee table displays cleanly on mobile width (390px)", "390x844", "1. Open '/admin/fees'.", "390x844", "No broken page overflow.", "Low", "Low", "Automatable - Playwright", ""),
    ])

    # 9. Admin Profile (8: WEB-141..148)
    specs.extend([
        ("Admin Profile", "Functional", "Verify AdminProfilePage loads signed-in admin via get_user_profile.php", "Admin userId=9001", "1. Open '/admin/profile'.", "user_id=9001", "Displays full_name, email, phone, role read-only.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Profile", "Security", "Verify AdminProfilePage rejects mismatched returned user_id or role", "Mock returns Student id=9201", "1. Open '/admin/profile'.", "Mismatch", "Service throws mismatch error; shows alert instead of wrong user's data.", "Critical", "High", "Automatable - Playwright", ""),
        ("Admin Profile", "Negative", "Verify missing profile response displays error cleanly", "Mock success=true, user=null", "1. Open '/admin/profile'.", "user:null", "Shows 'get_user_profile.php returned no admin profile.'", "High", "Medium", "Automatable - Playwright", ""),
        ("Admin Profile", "Negative", "Verify HTTP 500 displays alert and Retry", "Mock 500", "1. Open '/admin/profile'.", "HTTP 500", "Error alert visible.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Profile", "Security", "Verify password field is never rendered in AdminProfilePage", "Profile loaded", "1. Inspect DOM and text.", "No password value", "Zero password or hash visible.", "High", "High", "Automatable - Playwright", ""),
        ("Admin Profile", "UI", "Verify AdminProfilePage is strictly read-only (no edit/save buttons)", "Profile loaded", "1. Inspect buttons/inputs.", "Read-only", "No profile mutation controls exist.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Admin Profile", "Negative", "Verify stale session ('User not found') prompts sign-out", "Mock User not found", "1. Open '/admin/profile'.", "Stale ID", "Clear error feedback displayed.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Admin Profile", "Functional", "Verify sign-out from Admin workspace clears session and redirects", "Admin logged in", "1. Click Sign Out.", "N/A", "Redirects to '/login'; session cleared.", "High", "Medium", "Automatable - Playwright", ""),
    ])

    # 10. Staff Overview & Profile (12: WEB-149..160)
    specs.extend([
        ("Staff Overview", "Smoke", "Verify StaffOverviewPage loads total students count", "Staff logged in; mock count=95", "1. Open '/staff/overview'.", "count=95", "Students stat card displays '95'.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Overview", "Negative", "Verify invalid count response throws and renders safe alert", "Mock count:'bad'", "1. Open '/staff/overview'.", "count:'bad'", "Handled error message displayed.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Overview", "Negative", "Verify HTTP 500 on get_total_students degrades cleanly", "Mock 500", "1. Open '/staff/overview'.", "HTTP 500", "No white screen; alert shown.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Overview", "Navigation", "Verify quick links route to Attendance, Materials, Notifications, Messages", "StaffOverviewPage open", "1. Click each link.", "4 targets", "All route cleanly.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Staff Overview", "UI", "Verify Staff workspace uses emerald accent styling consistently", "Staff logged in", "1. Inspect page header.", "Staff theme", "Displays 'Staff workspace' cleanly.", "Low", "Low", "Automatable - Playwright", ""),
        ("Staff Profile", "Functional", "Verify StaffProfilePage loads from get_staff_profile.php", "Mock valid Staff profile", "1. Open '/staff/profile'.", "user_id=9101", "Renders name, email, phone, subject, DOJ.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Profile", "API", "Verify fallback to get_user_profile.php when get_staff_profile fails", "Staff endpoint fails -> user profile succeeds", "1. Open '/staff/profile'.", "Fallback", "Populates Staff details from fallback.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Profile", "Security", "Verify fallback rejects non-Staff role account", "Fallback returns Student", "1. Open '/staff/profile'.", "Role mismatch", "Shows error rather than exposing Student data.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Profile", "Negative", "Verify both endpoints failing shows error alert", "Both 500", "1. Open '/staff/profile'.", "Double 500", "Alert displayed cleanly.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Profile", "Security", "Verify password never exposed on StaffProfilePage", "Profile loaded", "1. Inspect DOM.", "No password", "Zero password values shown.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Profile", "UI", "Verify StaffProfilePage is strictly read-only", "Profile loaded", "1. Check form inputs.", "Read-only", "No edit/delete controls present.", "Low", "Low", "Automatable - Playwright", ""),
        ("Staff Profile", "Functional", "Verify missing/invalid optional fields render safe placeholders", "phone=null", "1. Open '/staff/profile'.", "null phone", "No literal 'null' rendered.", "Low", "Low", "Automatable - Playwright", ""),
    ])

    # 11. Staff Attendance (20: WEB-161..180)
    specs.extend([
        ("Staff Attendance", "Functional", "Verify StaffAttendancePage loads class options from get_students_for_attendance.php", "Mock students across 10-A, 11-A", "1. Open '/staff/attendance'.", "10-A, 11-A", "Class selector lists distinct actual class names.", "Critical", "High", "Automatable - Playwright", ""),
        ("Staff Attendance", "Functional", "Verify selecting class loads matching student roster", "Class 10-A selected", "1. Choose '10-A'.", "10-A", "Roster displays only 10-A students.", "Critical", "High", "Automatable - Playwright", ""),
        ("Staff Attendance", "Functional", "Verify selecting date fetches saved marks via get_class_attendance.php", "Class 10-A + date", "1. Change date to '2026-01-15'.", "2026-01-15", "Saved P/A marks pre-populate toggles.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Attendance", "UI", "Verify toggling student P -> A updates Present/Absent summary counts", "Roster of 4 students", "1. Mark 1 student Absent.", "3 P / 1 A", "Counters update live.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Attendance", "UI", "Verify Mark All Present / Absent bulk actions (if rendered) or individual toggles", "Roster loaded", "1. Toggle all students A then P.", "4 students", "Summary flips 0/4 then 4/0 accurately.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "Validation", "Verify submitting without class or empty roster is blocked", "No students loaded", "1. Click Submit.", "Empty roster", "Disabled or blocked with message; no POST.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "Functional", "Verify submitting attendance sends staff_id, class_name, attendance_date, attendance[]", "Mock submit success", "1. Mark 1 A, rest P.\n2. Submit.", "staff_id=9101", "POST body matches submit_attendance.php contract exactly.", "Critical", "High", "Automatable - Playwright", "Intercepted only — destructive DELETE"),
        ("Staff Attendance", "Functional", "Verify submit confirmation displays saved summary", "Mock returns inserted_count + summary", "1. Submit roster.", "2 inserted", "Success feedback displays accurate summary.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "Negative", "Verify invalid attendance list shape handled cleanly", "Mock returns attendance:'bad'", "1. Select class/date.", "Invalid shape", "Error alert displayed.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "Negative", "Verify invalid students list shape handled cleanly", "Mock returns students:null", "1. Open page.", "students:null", "Throws and shows clean error.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "Negative", "Verify get_class_attendance HTTP 500 degrades without crashing roster", "Students OK, attendance 500", "1. Select date.", "HTTP 500", "Error banner shown; roster still accessible.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "Negative", "Verify submit_attendance HTTP 500 preserves marked statuses for retry", "Mock 500", "1. Mark statuses.\n2. Submit.", "HTTP 500", "Marks remain intact; error alert shown.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Attendance", "Negative", "Verify submit_attendance success=false surfaces backend message", "Mock success=false", "1. Submit.", "Invalid status", "Error banner displays exact message.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "UI", "Verify switching class reloads roster and resets prior unsaved edits", "10-A edited, switch to 11-A", "1. Toggle student in 10-A.\n2. Switch to 11-A.", "Class switch", "11-A roster loads fresh marks cleanly.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "UI", "Verify switching date reloads marks for same class", "10-A selected", "1. Change date twice.", "2 dates", "Each date triggers get_class_attendance with updated date.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "Security", "Verify stale/invalid Staff profile shows re-login prompt", "user_id invalid", "1. Open '/staff/attendance'.", "User not found", "Blocks actions; prompts sign-out.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Attendance", "UI", "Verify search/filter within roster (if available) preserves marks", "Roster > 10", "1. Toggle student.\n2. Filter & clear.", "Filter", "Marked status persists.", "Low", "Low", "Automatable - Playwright", ""),
        ("Staff Attendance", "Functional", "Verify Refresh reloads saved server marks", "Roster loaded", "1. Click Refresh.", "Reload", "Fresh GET calls issued.", "Low", "Low", "Automatable - Playwright", ""),
        ("Staff Attendance", "UI", "Verify P/A normalization handles 'present'/'absent' lowercase server rows", "Mock returns 'present'/'absent'", "1. Load date.", "lowercase status", "Mapped cleanly to Present/Absent UI pills.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Attendance", "Responsive", "Verify attendance roster remains usable on 390px viewport", "390x844", "1. Open '/staff/attendance'.", "390x844", "Student name and P/A buttons remain accessible.", "Medium", "Low", "Automatable - Playwright", ""),
    ])

    # 12. Staff Study Materials (20: WEB-181..200)
    specs.extend([
        ("Staff Study Materials", "Functional", "Verify StaffMaterialsPage loads class selector from Student class values", "Mock students in 10-A, 11-A", "1. Open '/staff/materials'.", "10-A, 11-A", "Upload/filter class dropdown uses real Student class values.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Functional", "Verify selecting class lists materials from get_study_materials.php", "Mock 2 PDFs for 10-A", "1. Pick '10-A'.", "10-A", "Both PDFs render with title, subject, date, download/delete.", "Critical", "High", "Automatable - Playwright", ""),
        ("Staff Study Materials", "UI", "Verify empty class materials renders empty state", "Mock []", "1. Pick '11-A'.", "[]", "Clear empty-state shown.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Validation", "Verify PDF upload blocked when title, subject, or file missing", "Upload form open", "1. Click Upload with missing PDF.", "No file", "Blocked before POST /api/upload_study_material.php.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Validation", "Verify non-PDF file selection rejected client-side", "Select .txt file", "1. Attach notes.txt.", "text/plain", "Rejected with PDF-only message; no POST.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Functional", "Verify valid PDF upload sends multipart FormData with 5 fields", "Mock upload success", "1. Attach small QA PDF; fill title/subject/class.\n2. Upload.", "qa.pdf", "POST sends pdf, title, subject, class_name, uploaded_by.", "Critical", "High", "Automatable - Playwright", "Intercepted unless staging"),
        ("Staff Study Materials", "Functional", "Verify successful upload resets file input and refreshes list", "Mock success", "1. Upload PDF.", "qa.pdf", "Success message shown; list refreshes.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Negative", "Verify upload server failure keeps fields and shows error", "Mock success=false", "1. Upload PDF.", "Upload failed", "Error banner displayed.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Negative", "Verify upload HTTP 500 re-enables button cleanly", "Mock 500", "1. Upload PDF.", "HTTP 500", "Button re-enabled; error shown.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Functional", "Verify download link points to returned downloadUrl with safe attributes", "Material row loaded", "1. Inspect anchor href/target/rel.", "downloadUrl", "Valid PDF link rendered safely.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Functional", "Verify clicking Delete asks confirmation; Cancel sends no request", "Material row loaded", "1. Click Delete.\n2. Click Cancel.", "id=10", "No POST /api/delete_study_material.php fired.", "Critical", "High", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Functional", "Verify confirming Delete sends form-encoded material_id and refreshes", "Mock delete success", "1. Click Delete -> Confirm.", "material_id=10", "POST uses application/x-www-form-urlencoded; row removed.", "Critical", "High", "Automatable - Playwright", "Intercepted unless staging"),
        ("Staff Study Materials", "Negative", "Verify delete failure displays error and retains row", "Mock success=false / 500", "1. Confirm delete.", "HTTP 500", "Row remains; error displayed.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Negative", "Verify invalid materials list shape triggers error banner", "Mock materials:'bad'", "1. Select class.", "Invalid shape", "Error alert shown.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Negative", "Verify get_study_materials HTTP 500 shows error + Retry", "Mock 500", "1. Open class.", "HTTP 500", "Retry button re-requests list.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Security", "Verify invalid Staff profile blocks upload/delete actions", "Stale user_id", "1. Open '/staff/materials'.", "User not found", "Prompts sign-out/re-login; controls disabled.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Study Materials", "UI", "Verify subject filter/search narrows class materials cleanly", "4 PDFs in 10-A", "1. Filter by 'Physics'.", "Physics", "Matching items only.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Staff Study Materials", "UI", "Verify upload progress/loading state prevents double submission", "Delayed mock", "1. Double-click Upload.", "Delay: 1s", "Single POST fired.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Staff Study Materials", "UI", "Verify missing uploaded_at date formats gracefully", "uploaded_at=null", "1. Render row.", "null", "No 'Invalid Date' text.", "Low", "Low", "Automatable - Playwright", ""),
        ("Staff Study Materials", "Responsive", "Verify material cards and upload form stack cleanly on 390px", "390x844", "1. Open '/staff/materials'.", "390x844", "No horizontal overflow.", "Low", "Low", "Automatable - Playwright", ""),
    ])

    # 13. Staff Notifications (10: WEB-201..210)
    specs.extend([
        ("Staff Notifications", "Functional", "Verify merged feed calls both get_staff_notifications and get_announcements?role=staff", "Mock both endpoints", "1. Open '/staff/notifications'.", "2 sources", "Both endpoints called and combined.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Notifications", "Functional", "Verify duplicate notification/announcement IDs are deduplicated", "Both return id=42", "1. Open page.", "Duplicate ID 42", "Item #42 appears once only.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Notifications", "Negative", "Verify failure of get_staff_notifications still renders announcements + warning", "Source 1 returns 500", "1. Open page.", "Partial failure", "Announcements display with warning banner.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Notifications", "Negative", "Verify failure of get_announcements still renders staff notifications + warning", "Source 2 returns 500", "1. Open page.", "Partial failure", "Notifications display with warning banner.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Notifications", "Negative", "Verify both sources failing displays clear error state", "Both 500", "1. Open page.", "Double failure", "Error banner and Retry shown.", "High", "Medium", "Automatable - Playwright", ""),
        ("Staff Notifications", "UI", "Verify search filters merged notifications by title or message", "4 items", "1. Type 'exam' in search.", "Query: exam", "Filters accurately; clearing restores all.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Staff Notifications", "UI", "Verify Refresh button re-queries both sources", "Page loaded", "1. Click Refresh.", "Reload", "Both GET calls fire again.", "Low", "Low", "Automatable - Playwright", ""),
        ("Staff Notifications", "UI", "Verify empty feed shows friendly empty state", "Both return []", "1. Open page.", "[]", "No crash; empty state shown.", "Low", "Low", "Automatable - Playwright", ""),
        ("Staff Notifications", "Security", "Verify XSS payload inside notification body renders escaped", "Mock '<img src=x onerror=alert(1)>'", "1. Open page.", "XSS", "Escaped literal text.", "High", "High", "Automatable - Playwright", ""),
        ("Staff Notifications", "Responsive", "Verify notification cards wrap cleanly on mobile width", "390x844", "1. Open page.", "390x844", "Readable layout.", "Low", "Low", "Automatable - Playwright", ""),
    ])

    # 14. Student Overview & Profile (12: WEB-211..222)
    specs.extend([
        ("Student Overview", "Smoke", "Verify StudentOverviewPage displays attendance % from get_student_attendance.php", "Mock percent=85.5", "1. Open '/student/overview'.", "85.5", "Attendance card displays '85.5%'.", "High", "High", "Automatable - Playwright", ""),
        ("Student Overview", "Negative", "Verify invalid attendance percentage throws and shows error", "Mock percent='not-a-num'", "1. Open page.", "NaN", "Alert displayed; no 'NaN%'.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student Overview", "Negative", "Verify get_student_attendance HTTP 500 degrades cleanly", "Mock 500", "1. Open page.", "HTTP 500", "Fallback/error shown cleanly.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student Overview", "Navigation", "Verify quick links open My Classes, Materials, AI Quiz, Community", "StudentOverviewPage open", "1. Click each link.", "4 targets", "All route cleanly.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Student Overview", "UI", "Verify Student workspace theme displays cleanly", "Student logged in", "1. Check header.", "Violet theme", "Renders 'Student workspace'.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student Profile", "Functional", "Verify StudentProfilePage loads signed-in student via get_user_profile.php", "Mock Student 9201", "1. Open '/student/profile'.", "user_id=9201", "Name, email, phone, gender, DOJ, class_name render.", "High", "High", "Automatable - Playwright", ""),
        ("Student Profile", "Security", "Verify StudentProfilePage rejects mismatched account or non-Student role", "Mock returns Admin 9001", "1. Open '/student/profile'.", "Mismatch", "Service throws mismatch error; shows alert.", "Critical", "High", "Automatable - Playwright", ""),
        ("Student Profile", "Negative", "Verify missing profile response displays error alert", "Mock user=null", "1. Open page.", "user:null", "Shows no student profile error.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student Profile", "Security", "Verify password never exposed on StudentProfilePage", "Profile loaded", "1. Inspect DOM.", "No password", "Zero password values visible.", "High", "High", "Automatable - Playwright", ""),
        ("Student Profile", "UI", "Verify StudentProfilePage is strictly read-only", "Profile loaded", "1. Check inputs/buttons.", "Read-only", "No edit/delete controls exist.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student Profile", "Negative", "Verify stale session ('User not found') prompts sign-out", "Mock User not found", "1. Open page.", "Stale ID", "Displays clear re-login prompt.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student Profile", "Negative", "Verify HTTP 500 shows error and Retry", "Mock 500", "1. Open page.", "HTTP 500", "Retry reloads profile.", "Medium", "Medium", "Automatable - Playwright", ""),
    ])

    # 15. Student My Classes (10: WEB-223..232)
    specs.extend([
        ("Student My Classes", "Security", "Verify StudentClassesPage reads class_name from get_user_profile and never calls get_my_class.php", "Intercept requests", "1. Open '/student/subjects'.", "No get_my_class.php", "Zero calls to write-on-GET get_my_class.php.", "Critical", "High", "Automatable - Playwright", "Protects DB from side effect"),
        ("Student My Classes", "Functional", "Verify StudentClassesPage calls get_my_subjects.php?class_name=10-A", "Profile class_name='10-A'", "1. Open '/student/subjects'.", "10-A", "Renders assigned class and returned subjects.", "Critical", "High", "Automatable - Playwright", ""),
        ("Student My Classes", "Defect Verification", "Verify current PHP syntax error in get_my_subjects.php shows graceful error alert", "Live unpatched PHP / mock HTML parse err", "1. Open '/student/subjects'.", "PHP Parse error", "Shows readable error banner instead of blank screen.", "Critical", "Critical", "Automatable - Playwright", "Known PHP defect line 94"),
        ("Student My Classes", "UI", "Verify empty subjects list displays clean empty state", "Mock subjects=[]", "1. Open page.", "[]", "Clear message shown.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Student My Classes", "Negative", "Verify missing class_name in student profile skips get_my_subjects call", "Profile class_name=''", "1. Open page.", "class_name=''", "Displays missing class notice; avoids unscoped request.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student My Classes", "Negative", "Verify invalid subjects list payload handled safely", "Mock subjects:'bad'", "1. Open page.", "Invalid shape", "Error alert displayed.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student My Classes", "Negative", "Verify stale session prompts sign-out", "Mock User not found", "1. Open page.", "Stale ID", "Sign-out guidance shown.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student My Classes", "UI", "Verify subject card shows teacher, schedule, and progress when present", "Mock full subject", "1. Open page.", "Math / Mr. Rao", "All fields render cleanly.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Student My Classes", "UI", "Verify blank optional teacher/schedule degrade cleanly", "Empty strings", "1. Open page.", "''", "No broken labels or 'undefined'.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student My Classes", "Responsive", "Verify subject cards grid stacks cleanly on 390px width", "390x844", "1. Open page.", "390x844", "No horizontal overflow.", "Low", "Low", "Automatable - Playwright", ""),
    ])

    # 16. Student Study Materials (14: WEB-233..246)
    specs.extend([
        ("Student Study Materials", "Security", "Verify StudentMaterialsPage sends class_name from profile and NEVER requests all classes", "Profile class_name='10-A'", "1. Open '/student/materials'.\n2. Inspect query params.", "class_name=10-A", "get_study_materials.php always includes non-empty class_name.", "Critical", "High", "Automatable - Playwright", "Matches README design rule"),
        ("Student Study Materials", "Functional", "Verify matching class materials render with title, subject, download link", "Mock 2 PDFs for 10-A", "1. Open page.", "2 PDFs", "Both cards render cleanly.", "High", "High", "Automatable - Playwright", ""),
        ("Student Study Materials", "Security", "Verify StudentMaterialsPage exposes NO Upload or Delete buttons", "Materials loaded", "1. Inspect all buttons.", "Read-only Student", "Zero upload/delete controls exist (unlike Android bug).", "Critical", "High", "Automatable - Playwright", ""),
        ("Student Study Materials", "Negative", "Verify stale session ID (e.g. 822 'User not found') offers sign-out button", "Mock User not found", "1. Open '/student/materials'.", "Stale ID 822", "Displays stale-session banner with Sign out/re-login CTA.", "High", "High", "Automatable - Playwright", "Verified finding in README"),
        ("Student Study Materials", "UI", "Verify empty class materials (class name mismatch) renders empty state", "Mock []", "1. Open page.", "[]", "Clear message; never broadens query to all classes.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student Study Materials", "UI", "Verify search filters class materials by title", "3 PDFs", "1. Type 'ethics'.", "ethics", "Filters matching PDFs only.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Student Study Materials", "UI", "Verify subject filter narrows class materials", "3 PDFs (2 subjects)", "1. Select subject.", "Physics", "Only matching subject PDFs shown.", "Medium", "Low", "Automatable - Playwright", ""),
        ("Student Study Materials", "Functional", "Verify download link opens valid PDF URL", "Mock PDF URL", "1. Inspect href/target.", "downloadUrl", "Valid link present.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student Study Materials", "Negative", "Verify missing class_name in profile skips API call", "Profile class_name=''", "1. Open page.", "class_name=''", "Clear notice shown; no unscoped GET.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student Study Materials", "Negative", "Verify HTTP 500 on get_study_materials displays alert and Retry", "Mock 500", "1. Open page.", "HTTP 500", "Alert visible; Retry reloads.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student Study Materials", "Negative", "Verify invalid materials payload handled safely", "Mock materials:'bad'", "1. Open page.", "Invalid shape", "Error alert shown.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student Study Materials", "UI", "Verify clearing search and filter restores all class materials", "Filtered view", "1. Clear search & select All.", "Reset", "Full list returns.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student Study Materials", "UI", "Verify Refresh reloads materials from backend", "Page loaded", "1. Click Refresh.", "Reload", "Fresh GET dispatched.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student Study Materials", "Responsive", "Verify material cards stack cleanly on 390px viewport", "390x844", "1. Open page.", "390x844", "No horizontal overflow.", "Low", "Low", "Automatable - Playwright", ""),
    ])

    # 17. Student Announcements & Notifications (12: WEB-247..258)
    specs.extend([
        ("Student Announcements", "Functional", "Verify StudentAnnouncementsPage calls get_announcements.php?role=student", "Student logged in", "1. Open '/student/announcements'.", "role=student", "Displays student-targeted and all-role announcements.", "High", "High", "Automatable - Playwright", ""),
        ("Student Announcements", "UI", "Verify empty announcements renders empty state", "Mock []", "1. Open page.", "[]", "Clear empty message.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student Announcements", "Negative", "Verify HTTP 500 shows error alert and Retry", "Mock 500", "1. Open page.", "HTTP 500", "Retry works cleanly.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student Announcements", "UI", "Verify search filters announcements by keyword", "4 items", "1. Type keyword.", "Keyword", "Matches only.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student Announcements", "Security", "Verify XSS strings inside announcements render as text", "XSS probe", "1. Open page.", "<script>...", "Escaped safely.", "High", "High", "Automatable - Playwright", ""),
        ("Student Notifications", "Functional", "Verify merged feed calls get_student_notifications + get_announcements?role=student", "Student 9201", "1. Open '/student/notifications'.", "2 sources", "Both fetched and merged.", "High", "High", "Automatable - Playwright", ""),
        ("Student Notifications", "Functional", "Verify duplicate IDs across both sources are deduplicated", "ID 77 in both", "1. Open page.", "ID 77", "Appears once.", "High", "High", "Automatable - Playwright", ""),
        ("Student Notifications", "Negative", "Verify failure of one source displays warning while showing the other", "Source 1 returns 500", "1. Open page.", "Partial failure", "Remaining feed renders with warning.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student Notifications", "Negative", "Verify failure of both sources renders error alert + Retry", "Both 500", "1. Open page.", "Double 500", "Error alert visible.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student Notifications", "UI", "Verify search filters merged notifications accurately", "3 items", "1. Type query.", "Query", "Matching items only.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student Notifications", "UI", "Verify Refresh re-queries both sources", "Page loaded", "1. Click Refresh.", "Reload", "Both GETs fire.", "Low", "Low", "Automatable - Playwright", ""),
        ("Student Notifications", "UI", "Verify empty feed shows clean empty state", "Both []", "1. Open page.", "[]", "Clear message shown.", "Low", "Low", "Automatable - Playwright", ""),
    ])

    # 18. Student AI Quiz & Quiz Player (20: WEB-259..278)
    specs.extend([
        ("Student AI Quiz", "Functional", "Verify StudentAiQuizPage fetches get_quiz_subjects.php and displays ai_ready state", "Mock subjects + ai_ready=true", "1. Open '/student/quiz'.", "Physics, Maths", "Subjects populate selector; ai_ready indicator shown.", "Critical", "High", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Functional", "Verify latest quiz attempt loads from get_latest_quiz_result.php", "Mock valid attempt", "1. Open '/student/quiz'.", "score=80", "Displays subject, score, date cleanly.", "High", "High", "Automatable - Playwright", ""),
        ("Student AI Quiz", "UI", "Verify 'No attempts found' displays clean empty latest-attempt state", "Mock success=false, message='No attempts found'", "1. Open '/student/quiz'.", "No attempts", "Treated as null (not an error banner).", "High", "Medium", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Negative", "Verify get_latest_quiz_result HTTP 500 surfaces readable alert", "Mock 500", "1. Open '/student/quiz'.", "HTTP 500", "Alert shown; catalog still usable.", "High", "High", "Automatable - Playwright", "Known issue noted in README"),
        ("Student AI Quiz", "Security", "Verify get_latest_quiz_result returning a different student_id is rejected", "Mock student_id=9999 for 9201", "1. Open '/student/quiz'.", "Mismatch ID", "Service throws 'returned a different student account.'", "Critical", "High", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Negative", "Verify invalid latest-attempt date or score>100 rejected by validator", "Mock score=150", "1. Open '/student/quiz'.", "score=150", "Throws invalid attempt details error.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Negative", "Verify Django unreachable error from get_quiz_subjects displays alert", "Mock curl error", "1. Open '/student/quiz'.", "Django down", "Alert displayed cleanly; Start disabled.", "High", "High", "Automatable - Playwright", ""),
        ("Student AI Quiz", "UI", "Verify difficulty selector supports Easy, Medium, and Hard", "Subjects loaded", "1. Check difficulty options.", "Easy/Medium/Hard", "All 3 selectable.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Validation", "Verify starting quiz without subject is blocked", "No subject chosen", "1. Click Start.", "subject=''", "Blocked before POST /api/start_quiz.php.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Functional", "Verify start_quiz POST sends subject and difficulty", "Mock 5 valid MCQs", "1. Pick Physics/Medium.\n2. Start.", "Physics/Medium", "Player opens with Q1 of 5.", "Critical", "High", "Automatable - Playwright", "Intercepted unless staging"),
        ("Student AI Quiz", "Validation", "Verify start_quiz returning != 5 questions is rejected by parser", "Mock 4 questions", "1. Start quiz.", "length=4", "Throws 'start_quiz.php must return exactly 5 questions.'", "High", "High", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Validation", "Verify start_quiz returning duplicate question IDs is rejected", "Mock two questions with id=1", "1. Start quiz.", "dup id=1", "Throws incomplete question error.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Validation", "Verify start_quiz returning blank option text is rejected", "option_c=''", "1. Start quiz.", "Blank option", "Throws incomplete question error.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Validation", "Verify advancing without choosing an option is blocked", "Q1 displayed", "1. Click Next.", "No answer", "Blocked until A/B/C/D selected.", "High", "High", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Functional", "Verify navigating Q1..Q5 allows changing selected answer before submit", "5 MCQs active", "1. Answer Q1=A, move to Q2, return or change option.", "Update answer", "Updated answer sent in submit payload.", "High", "Medium", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Functional", "Verify submit_quiz POST sends quiz_id, answers, student_id, subject, class=''", "All 5 answered", "1. Submit Q5.", "5 answers", "Payload matches submitStudentQuiz contract.", "Critical", "High", "Automatable - Playwright", "Intercepted unless staging"),
        ("Student AI Quiz", "Functional", "Verify quiz result view shows score, percentage, ai_used, and per-question review", "Mock valid SubmitQuizResponse", "1. Submit quiz.", "4/5 (80%)", "Displays score, %, and correct/incorrect answer review.", "Critical", "High", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Validation", "Verify submit_quiz with percentage > 100 or invalid results array rejected", "Mock percentage=120", "1. Submit quiz.", "percentage=120", "Throws 'invalid score details' error.", "Medium", "Medium", "Automatable - Playwright", ""),
        ("Student AI Quiz", "Negative", "Verify submit_quiz network error shows retry-safe alert", "Mock 500", "1. Submit quiz.", "HTTP 500", "Alert displayed; app remains stable.", "High", "High", "Automatable - Playwright", ""),
        ("Student AI Quiz", "UI", "Verify empty subject catalog disables Start cleanly", "Mock subjects=[]", "1. Open '/student/quiz'.", "[]", "Shows empty message; cannot start quiz.", "Medium", "Low", "Automatable - Playwright", ""),
    ])

    # 19. Shared Community Chat (14: WEB-279..292)
    specs.extend([
        ("Community Chat", "Functional", "Verify Staff '/staff/messages' pre-validates Staff profile before polling", "Staff 9101", "1. Open '/staff/messages'.", "role=STAFF", "Calls fetchStaffProfile then get_messages.php?user_id=9101&role=STAFF.", "Critical", "High", "Automatable - Playwright", ""),
        ("Community Chat", "Functional", "Verify Student '/student/community' pre-validates Student profile before polling", "Student 9201", "1. Open '/student/community'.", "role=STUDENT", "Calls fetchStudentProfile then get_messages.php?user_id=9201&role=STUDENT.", "Critical", "High", "Automatable - Playwright", ""),
        ("Community Chat", "Functional", "Verify mergeMessages deduplicates overlapping IDs and sorts ascending", "Poll returns IDs 5002, 5001, 5001", "1. Wait for poll.", "Dup 5001", "Renders 5001 then 5002 exactly once each.", "High", "High", "Automatable - Playwright", ""),
        ("Community Chat", "Functional", "Verify own messages align right ('You') and opposite role left", "Staff + Student messages", "1. Load thread.", "senderId=userId", "Own bubble right-aligned labeled 'You'; peer left-aligned.", "High", "Medium", "Automatable - Playwright", ""),
        ("Community Chat", "Functional", "Verify automatic polling repeats every 4 seconds while open", "Mock clock / wait", "1. Advance fake timer 8,500ms.", "4000ms interval", "Polling triggers twice more automatically.", "High", "High", "Automatable - Playwright", ""),
        ("Community Chat", "Stability", "Verify automatic polling stops after POLL_FAILURE_LIMIT = 6 failures", "Mock 500", "1. Advance 6 poll cycles.", "6 failures", "Alert reads 'Automatic polling stopped; use Refresh to try again.'", "High", "High", "Automatable - Playwright", ""),
        ("Community Chat", "Functional", "Verify manual Refresh restarts polling after failure stop", "Stopped polling", "1. Restore mock 200.\n2. Click Refresh.", "Recovery", "Messages load and polling resumes.", "High", "Medium", "Automatable - Playwright", ""),
        ("Community Chat", "Negative", "Verify stale session ('User not found') disables composer and shows Sign out CTA", "Profile returns User not found", "1. Open chat.", "Stale ID", "Textarea and Send disabled; Sign out button visible.", "High", "High", "Automatable - Playwright", ""),
        ("Community Chat", "Validation", "Verify blank or whitespace-only draft keeps Send disabled", "Chat open", "1. Type '   '.", "Whitespace", "Send button remains disabled.", "High", "Medium", "Automatable - Playwright", ""),
        ("Community Chat", "Functional", "Verify valid Send posts to opposite role and appends returned inserted message", "Mock send success w/ inserted", "1. Type 'Hello'.\n2. Click Send.", "Hello", "Draft clears; new bubble appended immediately.", "Critical", "High", "Automatable - Playwright", "Intercepted unless staging"),
        ("Community Chat", "Negative", "Verify send error does NOT auto-retry and displays manual refresh guidance", "Mock send 500", "1. Send message.", "HTTP 500", "Exactly 1 POST sent; alert warns no auto-retry; draft kept.", "High", "High", "Automatable - Playwright", ""),
        ("Community Chat", "Functional", "Verify leaving page aborts active fetch and clears timeout cleanly", "Chat open", "1. Navigate away immediately.", "Unmount", "No leaked timers or post-unmount state errors.", "High", "Medium", "Automatable - Playwright", ""),
        ("Community Chat", "Security", "Verify XSS probe in message renders strictly as escaped text", "Mock '<img src=x onerror=alert(1)>'", "1. Load thread.", "XSS", "Literal text displayed; zero alert.", "Critical", "High", "Automatable - Playwright", ""),
        ("Community Chat", "UI", "Verify auto-scroll brings newest message into view", "20 messages", "1. Append message #21.", "Scroll", "Container scrolls to bottom sentinel.", "Low", "Low", "Automatable - Playwright", ""),
    ])

    # 20. Cross-Browser, Vite Proxy & Build (8: WEB-293..300)
    specs.extend([
        ("Cross-Browser & Build", "Compatibility", "Verify Login + Admin Overview smoke pass on Chromium", "Playwright Chromium", "1. Run auth + admin smoke.", "Chromium", "All assertions green.", "High", "High", "Automatable - Playwright", "Needs Playwright install"),
        ("Cross-Browser & Build", "Compatibility", "Verify Login + Student Overview smoke pass on Firefox", "Playwright Firefox", "1. Run auth + student smoke.", "Firefox", "All assertions green.", "High", "Medium", "Automatable - Playwright", "Needs Playwright install"),
        ("Cross-Browser & Build", "Compatibility", "Verify Login + Community Chat smoke pass on WebKit", "Playwright WebKit", "1. Run auth + chat smoke.", "WebKit", "All assertions green.", "Medium", "Medium", "Automatable - Playwright", "Needs Playwright install"),
        ("Cross-Browser & Build", "Integration", "Verify Vite dev proxy rewrites '/api/ping.php' to '/Learnify/ping.php'", "Vite dev + XAMPP staging", "1. Request '/api/ping.php' via dev server.", "Rewrite rule", "HTTP 200 JSON returned via proxy.", "High", "High", "Automatable - Playwright", ""),
        ("Cross-Browser & Build", "Build & Release", "Verify 'npm run build' succeeds with zero TypeScript errors", "learnify-web directory", "1. Run tsc -b && vite build.", "TypeScript 7 + Vite 8", "Exit code 0; dist/ generated.", "Critical", "High", "Automatable - CLI", "Note: large-chunk warning baseline"),
        ("Cross-Browser & Build", "Build & Release", "Verify production dist/ bundle contains zero DB credentials or secrets", "dist/ built", "1. Scan dist/assets/*.js for DB creds/passwords.", "Secret patterns", "Zero credentials leaked into client bundle.", "Critical", "Critical", "Automatable - Static Scanner", ""),
        ("Cross-Browser & Build", "Compatibility", "Verify hard reload on nested SPA route '/admin/users' resolves index.html", "Vite preview / SPA server", "1. Open '/admin/users'.\n2. Reload (F5).", "SPA fallback", "Page renders normally without HTTP 404.", "High", "Medium", "Automatable - Playwright", ""),
        ("Cross-Browser & Build", "Security", "Verify Axios baseURL uses VITE_API_BASE_URL without hardcoded localhost credentials", "Inspect apiClient.ts & .env.example", "1. Check config.", "VITE_API_BASE_URL=/api", "No secrets or prod hosts hardcoded.", "High", "Medium", "Automated - Static Scanner", ""),
    ])

    return _pack(specs, 300)
