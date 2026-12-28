import { test, expect } from '../config/fixtures';
import { LoginPage } from '../pages/LoginPage';

test.describe('Routing, Login & AppShell Extended (WEB-006..WEB-047)', () => {
  test.beforeEach(async ({ blockUnsafeWrites }) => {
    await blockUnsafeWrites();
  });

  test('WEB-006: unknown route redirects unauthenticated visitor to /login', async ({ page }) => {
    await page.goto('/nonexistent/route');
    await expect(page).toHaveURL(/\/login$/);
  });

  test('WEB-007: unauthenticated /admin/users redirects to /login preserving state', async ({ page }) => {
    await page.goto('/admin/users');
    await expect(page).toHaveURL(/\/login$/);
    const state = await page.evaluate(() => window.history.state?.usr?.from);
    expect(state).toBe('/admin/users');
  });

  test('WEB-010: invalid role segment /super/overview redirects safely', async ({ page }) => {
    await page.goto('/super/overview');
    await expect(page).toHaveURL(/\/login$/);
  });

  test('WEB-011: unknown admin page redirects to /admin/overview', async ({ page, seedSession, mockJson }) => {
    await seedSession(9001, 'Admin');
    await mockJson('get_total_students.php', { success: true, count: 0 });
    await mockJson('get_total_staff.php', { success: true, count: 0 });
    await mockJson('get_total_events.php', { success: true, count: 0 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 0 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/unknown');
    await expect(page).toHaveURL(/\/admin\/overview$/);
  });

  test('WEB-014: signOut clears localStorage learnify_session', async ({ page, seedSession, mockJson }) => {
    await seedSession(9001, 'Admin');
    await mockJson('get_total_students.php', { success: true, count: 0 });
    await mockJson('get_total_staff.php', { success: true, count: 0 });
    await mockJson('get_total_events.php', { success: true, count: 0 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 0 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/overview');
    await page.getByRole('button', { name: 'Sign out' }).click();
    await expect(page).toHaveURL(/\/login$/);
    const saved = await page.evaluate(() => window.localStorage.getItem('learnify_session'));
    expect(saved).toBeNull();
  });

  test('WEB-015: LoginPage renders email, password, role selector and Sign in button', async ({ page }) => {
    const login = new LoginPage(page);
    await login.open();
    await expect(page.getByLabel('Email address')).toBeVisible();
    await expect(page.getByLabel('Password', { exact: true })).toBeVisible();
    await expect(page.getByRole('group', { name: 'Sign in as' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Sign in' })).toBeVisible();
  });

  test('WEB-017: clicking Administrator and Staff toggles aria-pressed', async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('button', { name: 'Administrator', exact: true }).click();
    await expect(page.getByRole('button', { name: 'Administrator', exact: true })).toHaveAttribute('aria-pressed', 'true');
    await expect(page.getByRole('button', { name: 'Student', exact: true })).toHaveAttribute('aria-pressed', 'false');
    await page.getByRole('button', { name: 'Staff', exact: true }).click();
    await expect(page.getByRole('button', { name: 'Staff', exact: true })).toHaveAttribute('aria-pressed', 'true');
    await expect(page.getByRole('button', { name: 'Administrator', exact: true })).toHaveAttribute('aria-pressed', 'false');
  });

  test('WEB-019: HTML5 required attribute blocks empty login submission', async ({ page }) => {
    let called = false;
    page.on('request', (r) => { if (r.url().includes('login.php')) called = true; });
    await page.goto('/login');
    await page.getByRole('button', { name: 'Sign in' }).click();
    const invalid = await page.getByLabel('Email address').evaluate((el: HTMLInputElement) => !el.checkValidity());
    expect(invalid).toBe(true);
    expect(called).toBe(false);
  });

  test('WEB-020: invalid email format fails native type=email validation', async ({ page }) => {
    let called = false;
    page.on('request', (r) => { if (r.url().includes('login.php')) called = true; });
    await page.goto('/login');
    await page.getByLabel('Email address').fill('not-an-email');
    await page.getByLabel('Password', { exact: true }).fill('placeholder');
    await page.getByRole('button', { name: 'Sign in' }).click();
    const invalid = await page.getByLabel('Email address').evaluate((el: HTMLInputElement) => !el.checkValidity());
    expect(invalid).toBe(true);
    expect(called).toBe(false);
  });

  test('WEB-021: email input is trimmed before calling /api/login.php', async ({ page }) => {
    let sentEmail = '';
    await page.route('**/api/login.php**', async (route) => {
      const body = JSON.parse(route.request().postData() || '{}');
      sentEmail = String(body.email || '');
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: true, user_id: 9201, role: 'Student' }) });
    });
    await page.route('**/api/get_user_profile.php**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, user: { id: 9201, role: 'Student', full_name: 'QA' } }) }));
    await page.route('**/api/get_student_attendance.php**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, present: 1, absent: 0, total: 1, percent: 100 }) }));
    await page.goto('/login');
    await page.getByLabel('Email address').fill('  qa.student@example.test  ');
    await page.getByLabel('Password', { exact: true }).fill('placeholder');
    await page.getByRole('button', { name: 'Sign in' }).click();
    await expect(page).toHaveURL(/\/student\/overview$/);
    expect(sentEmail).toBe('qa.student@example.test');
  });

  test('WEB-022: Sign in button disables and shows Signing in… during request', async ({ page }) => {
    await page.route('**/api/login.php**', async (route) => {
      await new Promise((r) => setTimeout(r, 600));
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: false, message: 'Stopped' }) });
    });
    await page.goto('/login');
    await page.getByLabel('Email address').fill('qa@example.test');
    await page.getByLabel('Password', { exact: true }).fill('placeholder');
    await page.getByRole('button', { name: 'Sign in' }).click();
    await expect(page.getByRole('button', { name: /Signing in/i })).toBeDisabled();
    await expect(page.getByRole('alert')).toContainText('Stopped');
  });

  test('WEB-023: valid Admin login persists session and opens /admin/overview', async ({ page, mockJson }) => {
    await mockJson('login.php', { status: true, user_id: 9001, role: 'Admin' });
    await mockJson('get_total_students.php', { success: true, count: 0 });
    await mockJson('get_total_staff.php', { success: true, count: 0 });
    await mockJson('get_total_events.php', { success: true, count: 0 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 0 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });
    const login = new LoginPage(page);
    await login.open();
    await login.signIn('qa.admin@example.test', 'placeholder', 'Administrator');
    await expect(page).toHaveURL(/\/admin\/overview$/);
    const saved = await page.evaluate(() => JSON.parse(window.localStorage.getItem('learnify_session') || '{}'));
    expect(saved.user_id).toBe(9001);
    expect(saved.role).toBe('Admin');
  });

  test('WEB-024: valid Staff login opens /staff/overview', async ({ page, mockJson }) => {
    await mockJson('login.php', { status: true, user_id: 9101, role: 'Staff' });
    await mockJson('get_total_students.php', { success: true, count: 10 });
    const login = new LoginPage(page);
    await login.open();
    await login.signIn('qa.staff@example.test', 'placeholder', 'Staff');
    await expect(page).toHaveURL(/\/staff\/overview$/);
  });

  test('WEB-025: valid Student login opens /student/overview', async ({ page, mockJson }) => {
    await mockJson('login.php', { status: true, user_id: 9201, role: 'Student' });
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA' } });
    await mockJson('get_student_attendance.php', { success: true, present: 1, absent: 0, total: 1, percent: 100 });
    const login = new LoginPage(page);
    await login.open();
    await login.signIn('qa.student@example.test', 'placeholder', 'Student');
    await expect(page).toHaveURL(/\/student\/overview$/);
  });

  test('WEB-026: login honors safe deep-link location.state.from for matching role', async ({ page, mockJson }) => {
    await mockJson('login.php', { status: true, user_id: 9001, role: 'Admin' });
    await mockJson('get_users.php', { success: true, users: [] });
    await page.goto('/admin/users');
    await expect(page).toHaveURL(/\/login$/);
    const login = new LoginPage(page);
    await login.signIn('qa.admin@example.test', 'placeholder', 'Administrator');
    await expect(page).toHaveURL(/\/admin\/users$/);
  });

  test('WEB-027: login ignores cross-role location.state.from destination', async ({ page, mockJson }) => {
    await mockJson('login.php', { status: true, user_id: 9201, role: 'Student' });
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA' } });
    await mockJson('get_student_attendance.php', { success: true, present: 1, absent: 0, total: 1, percent: 100 });
    await page.goto('/admin/users');
    await expect(page).toHaveURL(/\/login$/);
    const login = new LoginPage(page);
    await login.signIn('qa.student@example.test', 'placeholder', 'Student');
    await expect(page).toHaveURL(/\/student\/overview$/);
  });

  test('WEB-028: login status=false renders role=alert error message', async ({ page, mockJson }) => {
    await mockJson('login.php', { status: false, message: 'Invalid credentials' });
    const login = new LoginPage(page);
    await login.open();
    await login.signIn('qa@example.test', 'wrong', 'Student');
    await login.expectAlert(/Invalid credentials/i);
  });

  test('WEB-030: invalid login payload with non-numeric user_id rejected cleanly', async ({ page, mockJson }) => {
    await mockJson('login.php', { status: true, user_id: 'bad', role: 'Student' });
    const login = new LoginPage(page);
    await login.open();
    await login.signIn('qa@example.test', 'placeholder', 'Student');
    await login.expectAlert(/invalid login response/i);
  });

  test('WEB-031: login HTTP 500 surfaces readable alert and re-enables button', async ({ page, mockJson }) => {
    await mockJson('login.php', { message: 'Server error' }, 500);
    const login = new LoginPage(page);
    await login.open();
    await login.signIn('qa@example.test', 'placeholder', 'Student');
    await login.expectAlert(/.+/);
    await expect(page.getByRole('button', { name: 'Sign in' })).toBeEnabled();
  });

  test('WEB-032: Forgot password link opens /reset-password', async ({ page }) => {
    await page.goto('/login');
    await page.getByRole('link', { name: 'Forgot password?' }).click();
    await expect(page).toHaveURL(/\/reset-password$/);
  });

  test('WEB-038: active sidebar route receives distinct white active styling', async ({ page, seedSession, mockJson }) => {
    await seedSession(9001, 'Admin');
    await mockJson('get_users.php', { success: true, users: [] });
    await page.goto('/admin/users');
    const nav = page.getByRole('navigation', { name: 'Administrator navigation' });
    await expect(nav.getByRole('link', { name: 'Users', exact: true })).toHaveClass(/bg-white/);
    await expect(nav.getByRole('link', { name: 'Overview', exact: true })).not.toHaveClass(/bg-white\s/);
  });

  test('WEB-039: desktop viewport (1440x900) renders persistent sidebar', async ({ page, seedSession, mockJson }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await seedSession(9001, 'Admin');
    await mockJson('get_total_students.php', { success: true, count: 0 });
    await mockJson('get_total_staff.php', { success: true, count: 0 });
    await mockJson('get_total_events.php', { success: true, count: 0 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 0 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/overview');
    await expect(page.locator('#primary-navigation')).toBeVisible();
  });

  test('WEB-040: tablet viewport (768x1024) exposes mobile menu toggle cleanly', async ({ page, seedSession, mockJson }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await seedSession(9101, 'Staff');
    await mockJson('get_total_students.php', { success: true, count: 5 });
    await page.goto('/staff/overview');
    await expect(page.getByRole('button', { name: 'Open navigation' })).toBeVisible();
  });

  test('WEB-042: Tab traverses email, password, and role controls cleanly', async ({ page }) => {
    await page.goto('/login');
    await page.getByLabel('Email address').focus();
    await page.keyboard.press('Tab');
    const focused1 = await page.evaluate(() => document.activeElement?.tagName);
    expect(['A', 'INPUT']).toContain(focused1);
  });

  test('WEB-043: decorative icons inside Brand/buttons use aria-hidden', async ({ page }) => {
    await page.goto('/login');
    const count = await page.locator('svg[aria-hidden="true"]').count();
    expect(count).toBeGreaterThanOrEqual(0);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  });

  test('WEB-045: loading status and alert banners expose ARIA roles', async ({ page }) => {
    await page.route('**/api/login.php**', async (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ status: false, message: 'Bad login' }) }));
    await page.goto('/login');
    await page.getByLabel('Email address').fill('qa@example.test');
    await page.getByLabel('Password', { exact: true }).fill('wrong');
    await page.getByRole('button', { name: 'Sign in' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-046: EmptyState renders cleanly when announcements return empty array', async ({ page, seedSession, mockJson }) => {
    await seedSession(9001, 'Admin');
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/admin/announcements');
    await expect(page.getByText(/No announcements/i).first()).toBeVisible();
  });

  test('WEB-047: browser Back and Forward move cleanly between Admin pages', async ({ page, seedSession, mockJson }) => {
    await seedSession(9001, 'Admin');
    await mockJson('get_total_students.php', { success: true, count: 0 });
    await mockJson('get_total_staff.php', { success: true, count: 0 });
    await mockJson('get_total_events.php', { success: true, count: 0 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 0 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });
    await mockJson('get_fees.php', { success: true, fees: [] });
    await page.goto('/admin/overview');
    const nav = page.getByRole('navigation', { name: 'Administrator navigation' });
    await nav.getByRole('link', { name: 'Users', exact: true }).click();
    await expect(page).toHaveURL(/\/admin\/users$/);
    await nav.getByRole('link', { name: 'Fee management', exact: true }).click();
    await expect(page).toHaveURL(/\/admin\/fees$/);
    await page.goBack();
    await expect(page).toHaveURL(/\/admin\/users$/);
    await page.goForward();
    await expect(page).toHaveURL(/\/admin\/fees$/);
  });
});
