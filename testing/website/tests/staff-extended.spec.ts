import { test, expect } from '../config/fixtures';

const TODAY = (() => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
})();

const STAFF_PROFILE_OK = {
  success: true,
  staff: { id: 9101, full_name: 'QA Staff One', email: 'qa.staff@example.test', role: 'Staff', subject: 'Physics', phone: '9000011111' },
};

const STUDENTS_ROSTER = {
  success: true,
  students: [
    { id: 9201, full_name: 'QA Student Alpha', class_name: '10-A' },
    { id: 9202, full_name: 'QA Student Beta', class_name: '10-A' },
    { id: 9203, full_name: 'QA Student Gamma', class_name: '10-B' },
  ],
};

test.describe('Staff Workspace Extended (WEB-150..WEB-210)', () => {
  test.beforeEach(async ({ seedSession, blockUnsafeWrites }) => {
    await seedSession(9101, 'Staff');
    await blockUnsafeWrites();
  });

  // ── Staff Overview (4) ──────────────────────────────────────────────────────
  test('WEB-150: Invalid count response renders safe warning alert', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_total_students.php', { success: true, count: 'NaN' });
    await page.goto('/staff/overview');
    await expect(page.getByRole('status')).toBeVisible();
  });

  test('WEB-151: HTTP 500 on get_total_students degrades cleanly', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_total_students.php', { success: false, message: 'DB error' }, 500);
    await page.goto('/staff/overview');
    await expect(page.getByRole('heading', { name: 'QA Staff One' })).toBeVisible();
    await expect(page.getByRole('status')).toContainText(/could not be loaded/i);
  });

  test('WEB-152: Quick links route to Attendance, Materials, Notifications, Messages', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_total_students.php', { success: true, count: 42 });
    await page.goto('/staff/overview');
    const main = page.locator('main');
    await expect(main.getByRole('link', { name: /Attendance/i })).toHaveAttribute('href', '/staff/attendance');
    await expect(main.getByRole('link', { name: /Study materials/i })).toHaveAttribute('href', '/staff/materials');
    await expect(main.getByRole('link', { name: /Notifications/i })).toHaveAttribute('href', '/staff/notifications');
    await expect(main.getByRole('link', { name: /Messages/i })).toHaveAttribute('href', '/staff/messages');
  });

  test('WEB-153: Staff workspace uses emerald accent styling consistently', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_total_students.php', { success: true, count: 42 });
    await page.goto('/staff/overview');
    const eyebrow = page.locator('main').getByText('Staff workspace');
    await expect(eyebrow).toHaveClass(/emerald/);
  });

  // ── Staff Profile (6) ───────────────────────────────────────────────────────
  test('WEB-155: Falls back to get_user_profile.php when get_staff_profile fails', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', { success: false, message: 'Not available' }, 500);
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9101, role: 'Staff', full_name: 'Fallback Teacher', email: 'fallback@example.test', subject: 'Chemistry' },
    });
    await page.goto('/staff/profile');
    await expect(page.getByText('Fallback Teacher')).toBeVisible();
  });

  test('WEB-156: Fallback rejects non-Staff role account', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', { success: false, message: 'Missing' }, 500);
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9101, role: 'Student', full_name: 'Impostor', email: 'imp@example.test' },
    });
    await page.goto('/staff/profile');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-157: Both staff profile endpoints failing shows error alert', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', { success: false, message: 'Fail 1' }, 500);
    await mockJson('get_user_profile.php', { success: false, message: 'Fail 2' }, 500);
    await page.goto('/staff/profile');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-158: Password never exposed on StaffProfilePage', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', {
      success: true,
      staff: { ...STAFF_PROFILE_OK.staff, password: 'NEVER_DISPLAY_ME' },
    });
    await page.goto('/staff/profile');
    await expect(page.getByText('QA Staff One')).toBeVisible();
    await expect(page.getByText('NEVER_DISPLAY_ME')).toHaveCount(0);
    await expect(page.locator('input[type="password"]')).toHaveCount(0);
  });

  test('WEB-159: StaffProfilePage is strictly read-only', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await page.goto('/staff/profile');
    await expect(page.getByText('QA Staff One')).toBeVisible();
    await expect(page.getByRole('button', { name: /edit|save|update/i })).toHaveCount(0);
  });

  test('WEB-160: Missing optional fields render safe placeholders', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', {
      success: true,
      staff: { id: 9101, full_name: 'Minimal Staff', role: 'Staff' },
    });
    await page.goto('/staff/profile');
    await expect(page.getByText('Not provided').first()).toBeVisible();
  });

  // ── Staff Attendance (19) ───────────────────────────────────────────────────
  test('WEB-162: Selecting class loads matching student roster', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    await expect(page.getByText('QA Student Beta')).toBeVisible();
    await expect(page.getByText('QA Student Gamma')).toHaveCount(0);
  });

  test('WEB-163: Selecting date fetches saved marks via get_class_attendance.php', async ({ page, mockJson }) => {
    const urls: string[] = [];
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await page.route('**/api/get_class_attendance.php**', async (route) => {
      urls.push(route.request().url());
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({ success: true, attendance: [{ student_id: 9202, status: 'A' }] }),
      });
    });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await expect(page.getByText('1 Present')).toBeVisible();
    await expect(page.getByText('1 Absent')).toBeVisible();
    expect(urls.some((u) => u.includes('10-A'))).toBe(true);
  });

  test('WEB-164: Toggling student P -> A updates Present/Absent summary counts', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await expect(page.getByText('2 Present')).toBeVisible();
    await page.getByRole('group', { name: 'Attendance for QA Student Alpha' }).getByRole('button', { name: 'Absent' }).click();
    await expect(page.getByText('1 Present')).toBeVisible();
    await expect(page.getByText('1 Absent')).toBeVisible();
  });

  test('WEB-165: Individual Present/Absent toggle buttons reflect aria-pressed state', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    const grp = page.getByRole('group', { name: 'Attendance for QA Student Alpha' });
    await expect(grp.getByRole('button', { name: 'Present' })).toHaveAttribute('aria-pressed', 'true');
    await grp.getByRole('button', { name: 'Absent' }).click();
    await expect(grp.getByRole('button', { name: 'Absent' })).toHaveAttribute('aria-pressed', 'true');
  });

  test('WEB-166: Submitting without class or empty roster is blocked', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', { success: true, students: [] });
    await page.goto('/staff/attendance');
    await expect(page.getByRole('button', { name: 'Submit attendance' })).toHaveCount(0);
    await expect(page.getByText('No students found')).toBeVisible();
  });

  test('WEB-167: Submitting attendance sends staff_id, class_name, attendance_date, attendance[]', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    let captured = '';
    await page.route('**/api/submit_attendance.php**', async (route) => {
      captured = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Attendance saved.' }) });
    });
    page.once('dialog', (d) => d.accept());
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    await page.getByRole('button', { name: 'Submit attendance' }).click();
    await expect(page.getByText('Attendance saved.')).toBeVisible();
    const body = JSON.parse(captured);
    expect(body.staff_id).toBe(9101);
    expect(body.class_name).toBe('10-A');
    expect(body.attendance_date).toBe(TODAY);
    expect(Array.isArray(body.attendance)).toBe(true);
    expect(body.attendance.length).toBe(2);
  });

  test('WEB-168: Submit confirmation displays saved summary', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await mockJson('submit_attendance.php', { success: true, message: 'Saved 2 records for 10-A.' });
    page.once('dialog', (d) => d.accept());
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await page.getByRole('button', { name: 'Submit attendance' }).click();
    await expect(page.getByText('Saved 2 records for 10-A.')).toBeVisible();
  });

  test('WEB-169: Invalid attendance list shape handled cleanly', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: 'bad-shape' });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-170: Invalid students list shape handled cleanly', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', { success: true, students: 'not-array' });
    await page.goto('/staff/attendance');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-171: get_class_attendance HTTP 500 degrades without crashing page', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: false, message: 'DB failure' }, 500);
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByText('Saved attendance unavailable')).toBeVisible();
  });

  test('WEB-172: submit_attendance HTTP 500 preserves marked statuses for retry', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await mockJson('submit_attendance.php', { success: false, message: 'Server error' }, 500);
    page.once('dialog', (d) => d.accept());
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await page.getByRole('group', { name: 'Attendance for QA Student Alpha' }).getByRole('button', { name: 'Absent' }).click();
    await page.getByRole('button', { name: 'Submit attendance' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByText('1 Absent')).toBeVisible();
  });

  test('WEB-173: submit_attendance success=false surfaces backend message', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await mockJson('submit_attendance.php', { success: false, message: 'Date locked by admin' }, 200);
    page.once('dialog', (d) => d.accept());
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await page.getByRole('button', { name: 'Submit attendance' }).click();
    await expect(page.getByRole('alert')).toContainText('Date locked by admin');
  });

  test('WEB-174: Switching class reloads roster and resets prior unsaved edits', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await page.getByRole('group', { name: 'Attendance for QA Student Alpha' }).getByRole('button', { name: 'Absent' }).click();
    await expect(page.getByText('1 Absent')).toBeVisible();
    await page.getByLabel('Class').selectOption('10-B');
    await expect(page.getByText('QA Student Gamma')).toBeVisible();
    await expect(page.getByText('0 Absent')).toBeVisible();
  });

  test('WEB-175: Switching date reloads marks for same class', async ({ page, mockJson }) => {
    const dates: string[] = [];
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await page.route('**/api/get_class_attendance.php**', async (route) => {
      dates.push(route.request().url());
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, attendance: [] }) });
    });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await page.getByLabel('Attendance date').fill('2025-01-10');
    await expect.poll(() => dates.some((u) => u.includes('2025-01-10'))).toBe(true);
  });

  test('WEB-176: Stale/invalid Staff session blocks attendance submission', async ({ page, mockJson }) => {
    await page.addInitScript(() => window.localStorage.setItem('learnify_session', JSON.stringify({ user_id: 9101, role: 'Student' })));
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await page.goto('/staff/attendance');
    await expect(page).toHaveURL(/\/student\/overview|\/login/);
  });

  test('WEB-177: Search within roster preserves marks', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await page.getByRole('group', { name: 'Attendance for QA Student Alpha' }).getByRole('button', { name: 'Absent' }).click();
    await page.getByPlaceholder('Search name or ID…').fill('Beta');
    await expect(page.getByText('QA Student Beta')).toBeVisible();
    await expect(page.getByText('QA Student Alpha')).toHaveCount(0);
    await expect(page.getByText('1 Absent')).toBeVisible();
  });

  test('WEB-178: Retrying saved attendance reloads server marks', async ({ page, mockJson }) => {
    let calls = 0;
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await page.route('**/api/get_class_attendance.php**', async (route) => {
      calls += 1;
      if (calls === 1) {
        await route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Temp error' }) });
      } else {
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, attendance: [{ student_id: 9201, status: 'A' }] }) });
      }
    });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await page.getByRole('button', { name: 'Retry' }).click();
    await expect(page.getByText('1 Absent')).toBeVisible();
  });

  test('WEB-179: P/A normalization handles present/absent lowercase server rows', async ({ page, mockJson }) => {
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', {
      success: true,
      attendance: [
        { student_id: 9201, status: 'present' },
        { student_id: 9202, status: 'absent' },
      ],
    });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await expect(page.getByText('1 Present')).toBeVisible();
    await expect(page.getByText('1 Absent')).toBeVisible();
  });

  test('WEB-180: Attendance roster remains usable on 390px viewport', async ({ page, mockJson }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    await page.goto('/staff/attendance');
    await page.getByLabel('Class').selectOption('10-A');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });

  // ── Staff Study Materials (20) ──────────────────────────────────────────────
  test('WEB-181: StaffMaterialsPage loads class selector from Student class values', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await page.goto('/staff/materials');
    await expect(page.getByLabel('Student class').locator('option')).toContainText(['10-A', '10-B']);
  });

  test('WEB-182: Selecting class and loading lists materials', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 55, title: 'Wave Optics Notes', subject: 'Physics', class_name: '10-A', file_url: '/uploads/optics.pdf' }],
    });
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await expect(page.getByText('Wave Optics Notes')).toBeVisible();
  });

  test('WEB-183: Empty class materials renders empty state', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', { success: true, materials: [] });
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await expect(page.getByText('No materials found')).toBeVisible();
  });

  test('WEB-184: PDF upload blocked when title, subject, or file missing', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await page.goto('/staff/materials');
    await page.getByRole('button', { name: 'Upload material' }).click();
    const missing = await page.getByLabel('Title').evaluate((el) => (el as HTMLInputElement).validity.valueMissing);
    expect(missing).toBe(true);
  });

  test('WEB-185: Non-PDF file selection rejected client-side', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await page.goto('/staff/materials');
    await page.getByLabel('PDF file').setInputFiles({
      name: 'malware.exe',
      mimeType: 'application/octet-stream',
      buffer: Buffer.from('MZ'),
    });
    await expect(page.getByRole('alert')).toContainText(/pdf/i);
  });

  test('WEB-186: Valid PDF upload sends multipart FormData with 5 fields', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', { success: true, materials: [] });
    let capturedCt = '';
    let capturedBody = '';
    await page.route('**/api/upload_study_material.php**', async (route) => {
      capturedCt = route.request().headers()['content-type'] || '';
      capturedBody = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'PDF uploaded.' }) });
    });
    await page.goto('/staff/materials');
    await page.getByLabel('Title').fill('Kinematics PDF');
    await page.getByLabel('Subject').fill('Physics');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByLabel('PDF file').setInputFiles({
      name: 'kinematics.pdf',
      mimeType: 'application/pdf',
      buffer: Buffer.from('%PDF-1.4 sample'),
    });
    await page.getByRole('button', { name: 'Upload material' }).click();
    await expect(page.getByText('PDF uploaded.')).toBeVisible();
    expect(capturedCt).toContain('multipart/form-data');
    expect(capturedBody).toContain('title');
    expect(capturedBody).toContain('subject');
    expect(capturedBody).toContain('class_name');
    expect(capturedBody).toContain('uploaded_by');
  });

  test('WEB-187: Successful upload resets form inputs and refreshes list', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('upload_study_material.php', { success: true, message: 'Uploaded!' });
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 99, title: 'Refreshed PDF', subject: 'Physics', class_name: '10-A', file_url: '/uploads/ref.pdf' }],
    });
    await page.goto('/staff/materials');
    await page.getByLabel('Title').fill('Refreshed PDF');
    await page.getByLabel('Subject').fill('Physics');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByLabel('PDF file').setInputFiles({
      name: 'ref.pdf',
      mimeType: 'application/pdf',
      buffer: Buffer.from('%PDF-1.4 sample'),
    });
    await page.getByRole('button', { name: 'Upload material' }).click();
    await expect(page.getByLabel('Title')).toHaveValue('');
    await expect(page.getByText('Refreshed PDF')).toBeVisible();
  });

  test('WEB-188: Upload server failure keeps fields and shows error', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('upload_study_material.php', { success: false, message: 'Upload denied' }, 200);
    await page.goto('/staff/materials');
    await page.getByLabel('Title').fill('Keep Title');
    await page.getByLabel('Subject').fill('Math');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByLabel('PDF file').setInputFiles({
      name: 'keep.pdf',
      mimeType: 'application/pdf',
      buffer: Buffer.from('%PDF-1.4 sample'),
    });
    await page.getByRole('button', { name: 'Upload material' }).click();
    await expect(page.getByRole('alert')).toContainText('Upload denied');
    await expect(page.getByLabel('Title')).toHaveValue('Keep Title');
  });

  test('WEB-189: Upload HTTP 500 re-enables button cleanly', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('upload_study_material.php', { success: false, message: 'Server fault' }, 500);
    await page.goto('/staff/materials');
    await page.getByLabel('Title').fill('Retry Upload');
    await page.getByLabel('Subject').fill('Math');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByLabel('PDF file').setInputFiles({
      name: 'r.pdf',
      mimeType: 'application/pdf',
      buffer: Buffer.from('%PDF-1.4 sample'),
    });
    await page.getByRole('button', { name: 'Upload material' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Upload material' })).toBeEnabled();
  });

  test('WEB-190: Download link uses safe target=_blank rel=noreferrer attributes', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 12, title: 'Safe Link PDF', subject: 'Bio', class_name: '10-A', downloadUrl: 'https://example.test/safe.pdf' }],
    });
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    const link = page.getByRole('link', { name: 'Open PDF' });
    await expect(link).toHaveAttribute('rel', 'noreferrer');
    await expect(link).toHaveAttribute('target', '_blank');
  });

  test('WEB-191: Clicking Delete asks confirmation; Cancel sends no request', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 12, title: 'Cancel Del PDF', subject: 'Bio', class_name: '10-A', downloadUrl: 'https://example.test/c.pdf' }],
    });
    let deleted = false;
    await page.route('**/api/delete_study_material.php**', async (route) => {
      deleted = true;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true }) });
    });
    page.once('dialog', (d) => d.dismiss());
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await page.getByRole('button', { name: 'Delete Cancel Del PDF' }).click();
    expect(deleted).toBe(false);
    await expect(page.getByText('Cancel Del PDF')).toBeVisible();
  });

  test('WEB-192: Confirming Delete sends material_id and refreshes', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    let listCalls = 0;
    await page.route('**/api/get_study_materials.php**', async (route) => {
      listCalls += 1;
      const materials = listCalls === 1
        ? [{ id: 77, title: 'To Delete PDF', subject: 'Chem', class_name: '10-A', downloadUrl: 'https://example.test/d.pdf' }]
        : [];
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, materials }) });
    });
    let delPayload = '';
    await page.route('**/api/delete_study_material.php**', async (route) => {
      delPayload = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Deleted.' }) });
    });
    page.once('dialog', (d) => d.accept());
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await page.getByRole('button', { name: 'Delete To Delete PDF' }).click();
    await expect(page.getByText('No materials found')).toBeVisible();
    expect(delPayload).toContain('77');
  });

  test('WEB-193: Delete failure displays error and retains row', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 88, title: 'Protected PDF', subject: 'Chem', class_name: '10-A', downloadUrl: 'https://example.test/p.pdf' }],
    });
    await mockJson('delete_study_material.php', { success: false, message: 'Cannot delete' }, 500);
    page.once('dialog', (d) => d.accept());
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await page.getByRole('button', { name: 'Delete Protected PDF' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByText('Protected PDF')).toBeVisible();
  });

  test('WEB-194: Invalid materials list shape triggers error banner', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', { success: true, materials: 'bad' });
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-195: get_study_materials HTTP 500 shows error + Retry', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', { success: false, message: 'Down' }, 500);
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-196: Invalid Staff profile disables class options safely', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', { success: false, message: 'User not found' }, 200);
    await mockJson('get_user_profile.php', { success: false, message: 'User not found' }, 200);
    await page.goto('/staff/materials');
    await expect(page.getByRole('status')).toContainText(/user not found|could not load/i);
    await expect(page.getByLabel('Student class')).toBeDisabled();
  });

  test('WEB-197: Subject/title search narrows class materials cleanly', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [
        { id: 1, title: 'Algebra Sheet', subject: 'Math', class_name: '10-A' },
        { id: 2, title: 'Optics Sheet', subject: 'Physics', class_name: '10-A' },
      ],
    });
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await page.getByPlaceholder('Search title or subject…').fill('Optics');
    await expect(page.getByText('Optics Sheet')).toBeVisible();
    await expect(page.getByText('Algebra Sheet')).toHaveCount(0);
  });

  test('WEB-198: Upload loading state prevents double submission', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', { success: true, materials: [] });
    await page.route('**/api/upload_study_material.php**', async (route) => {
      await new Promise((r) => setTimeout(r, 350));
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Uploaded slow.' }) });
    });
    await page.goto('/staff/materials');
    await page.getByLabel('Title').fill('Slow PDF');
    await page.getByLabel('Subject').fill('Physics');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByLabel('PDF file').setInputFiles({
      name: 's.pdf',
      mimeType: 'application/pdf',
      buffer: Buffer.from('%PDF-1.4 sample'),
    });
    await page.getByRole('button', { name: 'Upload material' }).click();
    await expect(page.getByRole('button', { name: /Uploading/i })).toBeDisabled();
    await expect(page.getByText('Uploaded slow.')).toBeVisible();
  });

  test('WEB-199: Missing uploaded_at date formats gracefully', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await mockJson('get_study_materials.php', {
      success: true,
      materials: [{ id: 15, title: 'No Date PDF', subject: 'History', class_name: '10-A' }],
    });
    await page.goto('/staff/materials');
    await page.getByLabel('Student class').selectOption('10-A');
    await page.getByRole('button', { name: 'Load class materials' }).click();
    await expect(page.getByText('No Date PDF')).toBeVisible();
    await expect(page.getByText('History', { exact: true })).toBeVisible();
  });

  test('WEB-200: Material cards and upload form stack cleanly on 390px', async ({ page, mockJson }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await mockJson('get_staff_profile.php', STAFF_PROFILE_OK);
    await mockJson('get_students_for_attendance.php', STUDENTS_ROSTER);
    await page.goto('/staff/materials');
    await expect(page.getByText('Upload a PDF')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });

  // ── Staff Notifications (9) ─────────────────────────────────────────────────
  test('WEB-201: Merged feed calls both get_staff_notifications and get_announcements', async ({ page }) => {
    const called: string[] = [];
    await page.route('**/api/**', async (route) => {
      called.push(route.request().url());
      if (route.request().url().includes('get_staff_notifications.php')) {
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, notifications: [{ id: 1, title: 'Direct Staff Note', message: 'Check marks' }] }) });
        return;
      }
      if (route.request().url().includes('get_announcements.php')) {
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, announcements: [{ id: 2, title: 'School Wide Note', message: 'Holiday soon', send_to: 'Both' }] }) });
        return;
      }
      await route.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ success: false }) });
    });
    await page.goto('/staff/notifications');
    await expect(page.getByText('Direct Staff Note')).toBeVisible();
    await expect(page.getByText('School Wide Note')).toBeVisible();
    expect(called.some((u) => u.includes('get_staff_notifications.php'))).toBe(true);
    expect(called.some((u) => u.includes('get_announcements.php'))).toBe(true);
  });

  test('WEB-203: Failure of get_staff_notifications still renders announcements + warning', async ({ page, mockJson }) => {
    await mockJson('get_staff_notifications.php', { success: false, message: 'Down' }, 500);
    await mockJson('get_announcements.php', { success: true, announcements: [{ id: 2, title: 'Fallback Ann', message: 'Still here', send_to: 'Staff' }] });
    await page.goto('/staff/notifications');
    await expect(page.getByText('Fallback Ann')).toBeVisible();
    await expect(page.getByRole('status')).toContainText(/could not be loaded/i);
  });

  test('WEB-204: Failure of get_announcements still renders staff notifications + warning', async ({ page, mockJson }) => {
    await mockJson('get_staff_notifications.php', { success: true, notifications: [{ id: 1, title: 'Staff Only Note', message: 'Alive' }] });
    await mockJson('get_announcements.php', { success: false, message: 'Down' }, 500);
    await page.goto('/staff/notifications');
    await expect(page.getByText('Staff Only Note')).toBeVisible();
    await expect(page.getByRole('status')).toContainText(/could not be loaded/i);
  });

  test('WEB-205: Both staff notification sources failing displays error state', async ({ page, mockJson }) => {
    await mockJson('get_staff_notifications.php', { success: false, message: 'Down 1' }, 500);
    await mockJson('get_announcements.php', { success: false, message: 'Down 2' }, 500);
    await page.goto('/staff/notifications');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-206: Search filters merged staff notifications by title or message', async ({ page, mockJson }) => {
    await mockJson('get_staff_notifications.php', {
      success: true,
      notifications: [
        { id: 1, title: 'Exam Duty', message: 'Hall A' },
        { id: 2, title: 'Bus Schedule', message: 'Route 3' },
      ],
    });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/staff/notifications');
    await page.getByPlaceholder('Search title or message…').fill('Exam');
    await expect(page.getByText('Exam Duty')).toBeVisible();
    await expect(page.getByText('Bus Schedule')).toHaveCount(0);
  });

  test('WEB-207: Refresh button re-queries both staff notification sources', async ({ page }) => {
    let notifCalls = 0;
    let annCalls = 0;
    await page.route('**/api/get_staff_notifications.php**', async (route) => {
      notifCalls += 1;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, notifications: [] }) });
    });
    await page.route('**/api/get_announcements.php**', async (route) => {
      annCalls += 1;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, announcements: [] }) });
    });
    await page.goto('/staff/notifications');
    await expect(page.getByText('No notifications yet')).toBeVisible();
    await page.getByRole('button', { name: 'Refresh' }).click();
    await expect.poll(() => notifCalls).toBeGreaterThanOrEqual(2);
    await expect.poll(() => annCalls).toBeGreaterThanOrEqual(2);
  });

  test('WEB-208: Empty staff notification feed shows friendly empty state', async ({ page, mockJson }) => {
    await mockJson('get_staff_notifications.php', { success: true, notifications: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/staff/notifications');
    await expect(page.getByText('No notifications yet')).toBeVisible();
  });

  test('WEB-209: XSS payload inside staff notification body renders escaped', async ({ page, mockJson }) => {
    let alerted = false;
    page.on('dialog', async (d) => { alerted = true; await d.dismiss(); });
    await mockJson('get_staff_notifications.php', {
      success: true,
      notifications: [{ id: 1, title: 'XSS Test', message: '<script>alert(1)</script>' }],
    });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/staff/notifications');
    await expect(page.getByText('<script>alert(1)</script>')).toBeVisible();
    expect(alerted).toBe(false);
  });

  test('WEB-210: Staff notification cards wrap cleanly on mobile width', async ({ page, mockJson }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await mockJson('get_staff_notifications.php', {
      success: true,
      notifications: [{ id: 1, title: 'Mobile Wrap', message: 'Word '.repeat(30) }],
    });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/staff/notifications');
    await expect(page.getByText('Mobile Wrap')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });
});
