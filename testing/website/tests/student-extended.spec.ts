import { test, expect } from '../config/fixtures';

const STUDENT_PROFILE = {
  success: true,
  user: { id: 9201, role: 'Student', full_name: 'QA Student Alpha', email: 'qa.student@example.test', class_name: '10-A', phone: '9000022222' },
};

const ATTENDANCE_OK = { success: true, present: 45, absent: 5, total: 50, percent: 90 };

const QUIZ_CATALOG_OK = {
  success: true,
  subjects: ['Physics', 'Mathematics'],
  ai_ready: true,
};

const FIVE_QUESTIONS = [
  { id: 1, question: 'Q1 text?', option_a: 'Opt A1', option_b: 'Opt B1', option_c: 'Opt C1', option_d: 'Opt D1' },
  { id: 2, question: 'Q2 text?', option_a: 'Opt A2', option_b: 'Opt B2', option_c: 'Opt C2', option_d: 'Opt D2' },
  { id: 3, question: 'Q3 text?', option_a: 'Opt A3', option_b: 'Opt B3', option_c: 'Opt C3', option_d: 'Opt D3' },
  { id: 4, question: 'Q4 text?', option_a: 'Opt A4', option_b: 'Opt B4', option_c: 'Opt C4', option_d: 'Opt D4' },
  { id: 5, question: 'Q5 text?', option_a: 'Opt A5', option_b: 'Opt B5', option_c: 'Opt C5', option_d: 'Opt D5' },
];

test.describe('Student Workspace Extended (WEB-212..WEB-278)', () => {
  test.beforeEach(async ({ seedSession, blockUnsafeWrites }) => {
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
  });

  // ── Student Overview (4) ────────────────────────────────────────────────────
  test('WEB-212: Invalid attendance percentage shows error warning', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_student_attendance.php', { success: true, present: 10, absent: 0, total: 10, percent: 150 });
    await page.goto('/student/overview');
    await expect(page.getByText('Attendance summary unavailable')).toBeVisible();
  });

  test('WEB-213: get_student_attendance HTTP 500 degrades cleanly', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_student_attendance.php', { success: false, message: 'Server error' }, 500);
    await page.goto('/student/overview');
    await expect(page.getByRole('heading', { name: 'QA Student Alpha' })).toBeVisible();
    await expect(page.getByText('Attendance summary unavailable')).toBeVisible();
  });

  test('WEB-214: Quick links open My Classes, Materials, AI Quiz, Community', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_student_attendance.php', ATTENDANCE_OK);
    await page.goto('/student/overview');
    const main = page.locator('main');
    await expect(main.getByRole('link', { name: /My Classes/i })).toHaveAttribute('href', '/student/subjects');
    await expect(main.getByRole('link', { name: /Study materials/i })).toHaveAttribute('href', '/student/materials');
    await expect(main.getByRole('link', { name: /AI Quiz/i })).toHaveAttribute('href', '/student/quiz');
    await expect(main.getByRole('link', { name: /Community/i })).toHaveAttribute('href', '/student/community');
  });

  test('WEB-215: Student workspace violet theme displays cleanly', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_student_attendance.php', ATTENDANCE_OK);
    await page.goto('/student/overview');
    await expect(page.locator('main').getByText('Student workspace')).toHaveClass(/violet/);
  });

  // ── Student Profile (7) ─────────────────────────────────────────────────────
  test('WEB-216: StudentProfilePage loads signed-in student via get_user_profile.php', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await page.goto('/student/profile');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    await expect(page.getByText('10-A')).toBeVisible();
  });

  test('WEB-217: StudentProfilePage rejects mismatched account or non-Student role', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: true, user: { id: 9001, role: 'Admin', full_name: 'Wrong' } });
    await page.goto('/student/profile');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-218: Missing student profile response displays error alert', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: true });
    await page.goto('/student/profile');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-219: Password never exposed on StudentProfilePage', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', {
      success: true,
      user: { ...STUDENT_PROFILE.user, password: 'SECRET_STUDENT_PW' },
    });
    await page.goto('/student/profile');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    await expect(page.getByText('SECRET_STUDENT_PW')).toHaveCount(0);
    await expect(page.locator('input[type="password"]')).toHaveCount(0);
  });

  test('WEB-220: StudentProfilePage is strictly read-only', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await page.goto('/student/profile');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    await expect(page.getByRole('button', { name: /edit|save|update/i })).toHaveCount(0);
  });

  test('WEB-221: Stale session (User not found) displays error on StudentProfilePage', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: false, message: 'User not found' }, 200);
    await page.goto('/student/profile');
    await expect(page.getByRole('alert')).toContainText(/user not found/i);
  });

  test('WEB-222: Student profile HTTP 500 shows error and Retry', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: false, message: 'Fail' }, 500);
    await page.goto('/student/profile');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  // ── Student My Classes (9) ──────────────────────────────────────────────────
  test('WEB-224: StudentClassesPage calls get_my_subjects.php?class_name=10-A', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    const urls: string[] = [];
    await page.route('**/api/get_my_subjects.php**', async (route) => {
      urls.push(route.request().url());
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, subjects: [{ subject_name: 'Physics' }] }) });
    });
    await page.goto('/student/subjects');
    await expect(page.getByText('Physics')).toBeVisible();
    expect(urls.some((u) => u.includes('class_name=10-A'))).toBe(true);
  });

  test('WEB-225: PHP syntax error response in get_my_subjects shows graceful error alert', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await page.route('**/api/get_my_subjects.php**', async (route) => {
      await route.fulfill({ status: 500, contentType: 'text/html', body: '<b>Parse error</b>: syntax error' });
    });
    await page.goto('/student/subjects');
    await expect(page.getByText('Subjects unavailable')).toBeVisible();
  });

  test('WEB-226: Empty subjects list displays clean empty state', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_my_subjects.php', { success: true, subjects: [] });
    await page.goto('/student/subjects');
    await expect(page.getByText('No subjects found')).toBeVisible();
  });

  test('WEB-227: Missing class_name in student profile skips get_my_subjects call', async ({ page, mockJson }) => {
    let called = false;
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'No Class' } });
    await page.route('**/api/get_my_subjects.php**', async (route) => {
      called = true;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, subjects: [] }) });
    });
    await page.goto('/student/subjects');
    await expect(page.getByRole('alert')).toContainText(/No class is assigned/i);
    expect(called).toBe(false);
  });

  test('WEB-228: Invalid subjects list payload handled safely', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_my_subjects.php', { success: true, subjects: 'not-array' });
    await page.goto('/student/subjects');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-229: Stale session displays error on StudentClassesPage', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: false, message: 'User not found' }, 200);
    await page.goto('/student/subjects');
    await expect(page.getByRole('alert')).toContainText(/user not found/i);
  });

  test('WEB-230: Subject card shows teacher, schedule, and progress when present', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_my_subjects.php', {
      success: true,
      subjects: [{ subject_name: 'Biology', teacher_name: 'Dr. QA', schedule: 'Mon 10:00', progress: 75 }],
    });
    await page.goto('/student/subjects');
    await expect(page.getByText('Biology')).toBeVisible();
    await expect(page.getByText('Dr. QA')).toBeVisible();
    await expect(page.getByText('Mon 10:00')).toBeVisible();
    await expect(page.getByText('75%')).toBeVisible();
  });

  test('WEB-231: Blank optional teacher/schedule degrade cleanly', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_my_subjects.php', {
      success: true,
      subjects: [{ subject_name: 'Geography' }],
    });
    await page.goto('/student/subjects');
    await expect(page.getByText('Geography')).toBeVisible();
  });

  test('WEB-232: Subject cards grid stacks cleanly on 390px width', async ({ page, mockJson }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_my_subjects.php', {
      success: true,
      subjects: [{ subject_name: 'Physics', teacher_name: 'Teacher A', schedule: 'Mon', progress: 50 }],
    });
    await page.goto('/student/subjects');
    await expect(page.getByText('Physics')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });

  // ── Student Study Materials (13) ────────────────────────────────────────────
  test('WEB-233: StudentMaterialsPage sends class_name from profile', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    const urls: string[] = [];
    await page.route('**/api/get_study_materials.php**', async (route) => {
      urls.push(route.request().url());
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, materials: [] }) });
    });
    await page.goto('/student/materials');
    await expect(page.getByText('No materials available')).toBeVisible();
    expect(urls.some((u) => u.includes('class_name=10-A'))).toBe(true);
  });

  test('WEB-234: Matching class materials render with title, subject, download link', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 1, title: 'Force Notes', subject: 'Physics', downloadUrl: 'https://example.test/force.pdf' }],
    });
    await page.goto('/student/materials');
    await expect(page.getByText('Force Notes')).toBeVisible();
    await expect(page.getByRole('link', { name: 'Open PDF' })).toBeVisible();
  });

  test('WEB-236: Stale session ID offers sign-out button', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: false, message: 'User not found' }, 200);
    await page.goto('/student/materials');
    await expect(page.getByRole('button', { name: /Sign out and sign in again/i })).toBeVisible();
  });

  test('WEB-237: Empty class materials renders empty state', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', { success: true, materials: [] });
    await page.goto('/student/materials');
    await expect(page.getByText('No materials available')).toBeVisible();
  });

  test('WEB-238: Search filters student class materials by title', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [
        { id: 1, title: 'Algebra Notes', subject: 'Math' },
        { id: 2, title: 'Gravity Lab', subject: 'Physics' },
      ],
    });
    await page.goto('/student/materials');
    await page.getByPlaceholder('Search subject or topic…').fill('Gravity');
    await expect(page.getByText('Gravity Lab')).toBeVisible();
    await expect(page.getByText('Algebra Notes')).toHaveCount(0);
  });

  test('WEB-239: Subject filter narrows class materials', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [
        { id: 1, title: 'Algebra Notes', subject: 'Math' },
        { id: 2, title: 'Gravity Lab', subject: 'Physics' },
      ],
    });
    await page.goto('/student/materials');
    await page.getByRole('group', { name: 'Filter by subject' }).getByRole('button', { name: 'Math' }).click();
    await expect(page.getByText('Algebra Notes')).toBeVisible();
    await expect(page.getByText('Gravity Lab')).toHaveCount(0);
  });

  test('WEB-240: Download link opens valid safe PDF URL', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 1, title: 'PDF Test', subject: 'Physics', downloadUrl: 'https://example.test/doc.pdf' }],
    });
    await page.goto('/student/materials');
    await expect(page.getByRole('link', { name: 'Open PDF' })).toHaveAttribute('href', 'https://example.test/doc.pdf');
  });

  test('WEB-241: Missing class_name in profile skips materials API call', async ({ page, mockJson }) => {
    let called = false;
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'Unassigned' } });
    await page.route('**/api/get_study_materials.php**', async (route) => {
      called = true;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, materials: [] }) });
    });
    await page.goto('/student/materials');
    await expect(page.getByRole('alert')).toBeVisible();
    expect(called).toBe(false);
  });

  test('WEB-242: HTTP 500 on get_study_materials displays alert and Retry', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', { success: false, message: 'Server error' }, 500);
    await page.goto('/student/materials');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-243: Invalid student materials payload handled safely', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', { success: true, materials: 'bad' });
    await page.goto('/student/materials');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-244: Clearing search and filter restores all class materials', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [
        { id: 1, title: 'Algebra Notes', subject: 'Math' },
        { id: 2, title: 'Gravity Lab', subject: 'Physics' },
      ],
    });
    await page.goto('/student/materials');
    await page.getByRole('group', { name: 'Filter by subject' }).getByRole('button', { name: 'Math' }).click();
    await expect(page.getByText('Gravity Lab')).toHaveCount(0);
    await page.getByRole('group', { name: 'Filter by subject' }).getByRole('button', { name: 'All' }).click();
    await expect(page.getByText('Gravity Lab')).toBeVisible();
  });

  test('WEB-245: Refresh reloads student materials from backend', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    let calls = 0;
    await page.route('**/api/get_study_materials.php**', async (route) => {
      calls += 1;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, materials: [] }) });
    });
    await page.goto('/student/materials');
    await expect(page.getByText('No materials available')).toBeVisible();
    await page.getByRole('button', { name: 'Refresh' }).click();
    await expect.poll(() => calls).toBeGreaterThanOrEqual(2);
  });

  test('WEB-246: Student material cards stack cleanly on 390px viewport', async ({ page, mockJson }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await mockJson('get_user_profile.php', STUDENT_PROFILE);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 1, title: 'Long Study Material Title For Mobile', subject: 'Physics', downloadUrl: 'https://example.test/m.pdf' }],
    });
    await page.goto('/student/materials');
    await expect(page.getByText('Long Study Material Title For Mobile')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });

  // ── Student Announcements (5) ───────────────────────────────────────────────
  test('WEB-247: StudentAnnouncementsPage calls get_announcements.php with Student role', async ({ page }) => {
    const urls: string[] = [];
    await page.route('**/api/get_announcements.php**', async (route) => {
      urls.push(route.request().url());
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, announcements: [{ id: 1, title: 'Exam Date', message: 'May 10', send_to: 'Student' }] }) });
    });
    await page.goto('/student/announcements');
    await expect(page.getByText('Exam Date')).toBeVisible();
    expect(urls.some((u) => /role=Student/i.test(u))).toBe(true);
  });

  test('WEB-248: Empty student announcements renders empty state', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/student/announcements');
    await expect(page.getByText('No announcements yet')).toBeVisible();
  });

  test('WEB-249: Student announcements HTTP 500 shows error alert and Retry', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: false, message: 'Server fault' }, 500);
    await page.goto('/student/announcements');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-250: Search filters student announcements by keyword', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', {
      success: true,
      announcements: [
        { id: 1, title: 'Library Hours', message: 'Open till 6', send_to: 'Both' },
        { id: 2, title: 'Sports Day', message: 'Bring shoes', send_to: 'Student' },
      ],
    });
    await page.goto('/student/announcements');
    await page.getByPlaceholder('Search title or message…').fill('Sports');
    await expect(page.getByText('Sports Day')).toBeVisible();
    await expect(page.getByText('Library Hours')).toHaveCount(0);
  });

  test('WEB-251: XSS strings inside student announcements render as text', async ({ page, mockJson }) => {
    let alerted = false;
    page.on('dialog', async (d) => { alerted = true; await d.dismiss(); });
    await mockJson('get_announcements.php', {
      success: true,
      announcements: [{ id: 1, title: 'Probe', message: '<script>alert(1)</script>', send_to: 'Student' }],
    });
    await page.goto('/student/announcements');
    await expect(page.getByText('<script>alert(1)</script>')).toBeVisible();
    expect(alerted).toBe(false);
  });

  // ── Student Notifications (7) ───────────────────────────────────────────────
  test('WEB-252: Merged feed calls get_student_notifications + get_announcements', async ({ page }) => {
    const called: string[] = [];
    await page.route('**/api/**', async (route) => {
      called.push(route.request().url());
      if (route.request().url().includes('get_student_notifications.php')) {
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, notifications: [{ id: 1, title: 'Class Note', message: 'Bring book' }] }) });
        return;
      }
      if (route.request().url().includes('get_announcements.php')) {
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, announcements: [{ id: 2, title: 'School Note', message: 'Uniform check', send_to: 'Student' }] }) });
        return;
      }
      await route.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ success: false }) });
    });
    await page.goto('/student/notifications');
    await expect(page.getByText('Class Note')).toBeVisible();
    await expect(page.getByText('School Note')).toBeVisible();
    expect(called.some((u) => u.includes('get_student_notifications.php'))).toBe(true);
    expect(called.some((u) => u.includes('get_announcements.php'))).toBe(true);
  });

  test('WEB-253: Duplicate IDs across both student notification sources deduplicate', async ({ page, mockJson }) => {
    await mockJson('get_student_notifications.php', { success: true, notifications: [{ id: 5, title: 'Shared Alert', message: 'Once' }] });
    await mockJson('get_announcements.php', { success: true, announcements: [{ id: 5, title: 'Shared Alert', message: 'Once', send_to: 'Student' }] });
    await page.goto('/student/notifications');
    await expect(page.getByText('Shared Alert')).toHaveCount(1);
  });

  test('WEB-254: Failure of one student notification source shows warning and other source', async ({ page, mockJson }) => {
    await mockJson('get_student_notifications.php', { success: false, message: 'Fail' }, 500);
    await mockJson('get_announcements.php', { success: true, announcements: [{ id: 9, title: 'Still Visible', message: 'OK', send_to: 'Student' }] });
    await page.goto('/student/notifications');
    await expect(page.getByText('Still Visible')).toBeVisible();
    await expect(page.getByRole('status')).toContainText(/could not be loaded/i);
  });

  test('WEB-255: Failure of both student notification sources renders error alert + Retry', async ({ page, mockJson }) => {
    await mockJson('get_student_notifications.php', { success: false, message: 'Down 1' }, 500);
    await mockJson('get_announcements.php', { success: false, message: 'Down 2' }, 500);
    await page.goto('/student/notifications');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-256: Search filters merged student notifications accurately', async ({ page, mockJson }) => {
    await mockJson('get_student_notifications.php', {
      success: true,
      notifications: [
        { id: 1, title: 'Homework Due', message: 'Chapter 4' },
        { id: 2, title: 'Trip Form', message: 'Sign by Friday' },
      ],
    });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/student/notifications');
    await page.getByPlaceholder('Search title or message…').fill('Trip');
    await expect(page.getByText('Trip Form')).toBeVisible();
    await expect(page.getByText('Homework Due')).toHaveCount(0);
  });

  test('WEB-257: Refresh re-queries both student notification sources', async ({ page }) => {
    let n = 0;
    let a = 0;
    await page.route('**/api/get_student_notifications.php**', async (route) => {
      n += 1;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, notifications: [] }) });
    });
    await page.route('**/api/get_announcements.php**', async (route) => {
      a += 1;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, announcements: [] }) });
    });
    await page.goto('/student/notifications');
    await expect(page.getByText('No notifications yet')).toBeVisible();
    await page.getByRole('button', { name: 'Refresh' }).click();
    await expect.poll(() => n).toBeGreaterThanOrEqual(2);
    expect(a).toBeGreaterThanOrEqual(2);
  });

  test('WEB-258: Empty student notifications feed shows clean empty state', async ({ page, mockJson }) => {
    await mockJson('get_student_notifications.php', { success: true, notifications: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/student/notifications');
    await expect(page.getByText('No notifications yet')).toBeVisible();
  });

  // ── Student AI Quiz (17) ────────────────────────────────────────────────────
  test('WEB-259: StudentAiQuizPage fetches get_quiz_subjects and displays ai_ready state', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await page.goto('/student/quiz');
    await expect(page.getByText('AI evaluator configured')).toBeVisible();
    await expect(page.getByRole('list').getByText('Mathematics')).toBeVisible();
  });

  test('WEB-260: Latest quiz attempt loads from get_latest_quiz_result.php', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', {
      success: true,
      attempt: { attempt_id: 1, student_id: 9201, subject: 'Physics', score: 80, correct_answers: 4, total_questions: 5, created_at: '2026-02-01T10:00:00Z' },
    });
    await page.goto('/student/quiz');
    await expect(page.getByText('80%')).toBeVisible();
    await expect(page.getByText('4 of 5 correct')).toBeVisible();
  });

  test('WEB-262: get_latest_quiz_result HTTP 500 surfaces readable alert', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'History down' }, 500);
    await page.goto('/student/quiz');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-264: Invalid latest-attempt score>100 rejected by validator', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', {
      success: true,
      attempt: { attempt_id: 2, student_id: 9201, subject: 'Physics', score: 150, correct_answers: 5, total_questions: 5, created_at: '2026-02-01T10:00:00Z' },
    });
    await page.goto('/student/quiz');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-265: Django unreachable error from get_quiz_subjects displays alert', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', { success: false, message: 'Quiz service unreachable' }, 502);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await page.goto('/student/quiz');
    await expect(page.getByRole('alert')).toContainText(/unreachable/i);
  });

  test('WEB-266: Difficulty selector supports Easy, Medium, and Hard', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await page.goto('/student/quiz');
    const diff = page.getByLabel('Difficulty');
    await expect(diff.locator('option')).toHaveText(['Easy', 'Medium', 'Hard']);
  });

  test('WEB-267: Starting quiz without subject is disabled/blocked', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await page.goto('/student/quiz');
    await expect(page.getByRole('button', { name: 'Start quiz' })).toBeDisabled();
  });

  test('WEB-268: start_quiz POST sends subject and difficulty', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    let captured = '';
    await page.route('**/api/start_quiz.php**', async (route) => {
      captured = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, quiz_id: 'Q-1', questions: FIVE_QUESTIONS }) });
    });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByLabel('Difficulty').selectOption('Hard');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    await expect(page.getByText('Question 1 of 5')).toBeVisible();
    expect(captured).toContain('Physics');
    expect(captured).toContain('Hard');
  });

  test('WEB-270: start_quiz returning duplicate question IDs is rejected', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    const dup = FIVE_QUESTIONS.map((q) => ({ ...q, id: 1 }));
    await mockJson('start_quiz.php', { success: true, quiz_id: 'Q-DUP', questions: dup });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-271: start_quiz returning blank option text is rejected', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    const blank = FIVE_QUESTIONS.map((q, i) => (i === 0 ? { ...q, option_b: '' } : q));
    await mockJson('start_quiz.php', { success: true, quiz_id: 'Q-BL', questions: blank });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-272: Advancing without choosing an option is blocked', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await mockJson('start_quiz.php', { success: true, quiz_id: 'Q-1', questions: FIVE_QUESTIONS });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    await page.getByRole('button', { name: 'Next question' }).click();
    await expect(page.getByRole('alert')).toContainText(/Select an answer/i);
    await expect(page.getByText('Question 1 of 5')).toBeVisible();
  });

  test('WEB-273: Navigating Q1..Q5 allows changing selected answer before submit', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await mockJson('start_quiz.php', { success: true, quiz_id: 'Q-1', questions: FIVE_QUESTIONS });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    await page.getByRole('radio', { name: /Opt A1/ }).check();
    await page.getByRole('button', { name: 'Next question' }).click();
    await expect(page.getByText('Question 2 of 5')).toBeVisible();
    await page.getByRole('button', { name: 'Previous' }).click();
    await page.getByRole('radio', { name: /Opt B1/ }).check();
    await expect(page.getByRole('radio', { name: /Opt B1/ })).toBeChecked();
  });

  test('WEB-274: submit_quiz POST sends quiz_id, answers, student_id, subject', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await mockJson('start_quiz.php', { success: true, quiz_id: 'Q-99', questions: FIVE_QUESTIONS });
    let captured = '';
    await page.route('**/api/submit_quiz.php**', async (route) => {
      captured = route.request().postData() || '';
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          success: true,
          score: 5,
          total: 5,
          percentage: 100,
          ai_used: true,
          attempt_id: 501,
          results: FIVE_QUESTIONS.map((q) => ({ question_id: q.id, user_answer: 'A', correct_answer: 'A', is_correct: true })),
        }),
      });
    });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    for (let i = 0; i < 5; i += 1) {
      await page.getByRole('radio', { name: /Opt A/ }).check();
      await page.getByRole('button', { name: i === 4 ? 'Submit quiz' : 'Next question' }).click();
    }
    await expect(page.getByText('5 / 5')).toBeVisible();
    expect(captured).toContain('Q-99');
    expect(captured).toContain('9201');
    expect(captured).toContain('Physics');
  });

  test('WEB-275: Quiz result view shows score, percentage, ai_used, and per-question review', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await mockJson('start_quiz.php', { success: true, quiz_id: 'Q-7', questions: FIVE_QUESTIONS });
    await mockJson('submit_quiz.php', {
      success: true,
      score: 4,
      total: 5,
      percentage: 80,
      ai_used: true,
      attempt_id: 707,
      results: FIVE_QUESTIONS.map((q, idx) => ({ question_id: q.id, user_answer: 'A', correct_answer: idx === 0 ? 'B' : 'A', is_correct: idx !== 0 })),
    });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    for (let i = 0; i < 5; i += 1) {
      await page.getByRole('radio', { name: /Opt A/ }).check();
      await page.getByRole('button', { name: i === 4 ? 'Submit quiz' : 'Next question' }).click();
    }
    await expect(page.getByText('4 / 5')).toBeVisible();
    await expect(page.getByText('80%')).toBeVisible();
    await expect(page.getByText(/AI evaluator graded/i)).toBeVisible();
    await expect(page.getByText(/Saved MySQL attempt 707/i)).toBeVisible();
    await expect(page.getByText('Review this answer')).toBeVisible();
  });

  test('WEB-276: submit_quiz with percentage > 100 rejected cleanly', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await mockJson('start_quiz.php', { success: true, quiz_id: 'Q-BAD', questions: FIVE_QUESTIONS });
    await mockJson('submit_quiz.php', { success: true, score: 5, total: 5, percentage: 120, results: [] });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    for (let i = 0; i < 5; i += 1) {
      await page.getByRole('radio', { name: /Opt A/ }).check();
      await page.getByRole('button', { name: i === 4 ? 'Submit quiz' : 'Next question' }).click();
    }
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-277: submit_quiz network error shows retry-safe alert without auto-retry', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', QUIZ_CATALOG_OK);
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await mockJson('start_quiz.php', { success: true, quiz_id: 'Q-NET', questions: FIVE_QUESTIONS });
    let calls = 0;
    await page.route('**/api/submit_quiz.php**', async (route) => {
      calls += 1;
      await route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Lost connection' }) });
    });
    await page.goto('/student/quiz');
    await page.getByLabel('Subject').selectOption('Physics');
    await page.getByRole('button', { name: 'Start quiz' }).click();
    for (let i = 0; i < 5; i += 1) {
      await page.getByRole('radio', { name: /Opt A/ }).check();
      await page.getByRole('button', { name: i === 4 ? 'Submit quiz' : 'Next question' }).click();
    }
    await expect(page.getByRole('alert')).toContainText(/will not be retried automatically/i);
    expect(calls).toBe(1);
  });

  test('WEB-278: Empty subject catalog disables Start cleanly', async ({ page, mockJson }) => {
    await mockJson('get_quiz_subjects.php', { success: true, subjects: [], ai_ready: false });
    await mockJson('get_latest_quiz_result.php', { success: false, message: 'No attempts found' });
    await page.goto('/student/quiz');
    await expect(page.getByText('No quiz subjects found')).toBeVisible();
    await expect(page.getByLabel('Subject')).toBeDisabled();
    await expect(page.getByRole('button', { name: 'Start quiz' })).toBeDisabled();
  });
});
