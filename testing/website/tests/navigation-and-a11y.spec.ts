import { test, expect } from '../config/fixtures';

test.describe('AppShell, Navigation, Responsive & Accessibility (WEB-035..WEB-048)', () => {
  test.beforeEach(async ({ blockUnsafeWrites }) => {
    await blockUnsafeWrites();
  });

  test('WEB-035: Admin sidebar renders 6 navigation links', async ({ page, seedSession, mockJson }) => {
    await seedSession(9001, 'Admin');
    await mockJson('get_total_students.php', { success: true, count: 10 });
    await mockJson('get_total_staff.php', { success: true, count: 5 });
    await mockJson('get_total_events.php', { success: true, count: 2 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 90 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/overview');
    const nav = page.getByRole('navigation', { name: 'Administrator navigation' });
    await expect(nav.getByRole('link')).toHaveCount(6);
    for (const label of ['Overview', 'Users', 'Announcements', 'Events & holidays', 'Fee management', 'Profile']) {
      await expect(nav.getByRole('link', { name: label, exact: true })).toBeVisible();
    }
  });

  test('WEB-036: Staff sidebar renders 6 navigation links', async ({ page, seedSession, mockJson }) => {
    await seedSession(9101, 'Staff');
    await mockJson('get_total_students.php', { success: true, count: 10 });
    await page.goto('/staff/overview');
    const nav = page.getByRole('navigation', { name: 'Staff navigation' });
    await expect(nav.getByRole('link')).toHaveCount(6);
    for (const label of ['Overview', 'Attendance', 'Study materials', 'Notifications', 'Messages', 'Profile']) {
      await expect(nav.getByRole('link', { name: label, exact: true })).toBeVisible();
    }
  });

  test('WEB-037: Student sidebar renders 8 navigation links', async ({ page, seedSession, mockJson }) => {
    await seedSession(9201, 'Student');
    await mockJson('get_student_attendance.php', { success: true, percent: 88 });
    await page.goto('/student/overview');
    const nav = page.getByRole('navigation', { name: 'Student navigation' });
    await expect(nav.getByRole('link')).toHaveCount(8);
    for (const label of ['Overview', 'My Classes', 'Study materials', 'AI Quiz', 'Announcements', 'Notifications', 'Community', 'Profile']) {
      await expect(nav.getByRole('link', { name: label, exact: true })).toBeVisible();
    }
  });

  test('WEB-041: mobile viewport (390x844) renders without horizontal overflow', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto('/login');
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
    expect(overflow).toBe(false);
  });

  test('WEB-044: login page has single h1 and accessible form labels', async ({ page }) => {
    await page.goto('/login');
    await expect(page.getByRole('heading', { level: 1 })).toHaveCount(1);
    await expect(page.getByLabel('Email address')).toBeVisible();
    await expect(page.getByLabel('Password', { exact: true })).toBeVisible();
  });

  test('WEB-048: zero uncaught pageerrors during login load', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (err) => errors.push(err.message));
    await page.goto('/login');
    expect(errors).toEqual([]);
  });
});
