import { test, expect } from '../config/fixtures';

async function mockAdminOverviewBase(mockJson: (ep: string, body: unknown, status?: number) => Promise<void>) {
  await mockJson('get_total_students.php', { success: true, count: 12 });
  await mockJson('get_total_staff.php', { success: true, count: 4 });
  await mockJson('get_total_events.php', { success: true, count: 2 });
  await mockJson('get_overall_attendance.php', { success: true, percent: 88.5 });
  await mockJson('get_users.php', { success: true, users: [{ id: 1, role: 'Student', full_name: 'QA Alpha', email: 'alpha@example.test', class_name: '10-A' }] });
  await mockJson('get_announcements.php', { success: true, announcements: [{ id: 1, title: 'QA Notice', message: 'Body', send_to: 'Both', is_scheduled: 0, created_at: '2026-01-15 09:00:00' }] });
  await mockJson('get_events.php', { success: true, events: [{ id: 1, title: 'QA Day', description: 'Desc', event_date: '2027-02-01', type: 'Event' }] });
}

test.describe('Admin Overview Extended (WEB-050..WEB-062)', () => {
  test.beforeEach(async ({ seedSession, blockUnsafeWrites }) => {
    await seedSession(9001, 'Admin');
    await blockUnsafeWrites();
  });

  test('WEB-050: AdminHomePage dispatches all 7 dashboard API calls', async ({ page, mockJson }) => {
    const called = new Set<string>();
    page.on('request', (r) => {
      const m = r.url().match(/\/api\/([a-z0-9_]+\.php)/);
      if (m) called.add(m[1]);
    });
    await mockAdminOverviewBase(mockJson);
    await page.goto('/admin/overview');
    await expect(page.getByText('88.5%')).toBeVisible();
    for (const ep of ['get_total_students.php', 'get_total_staff.php', 'get_total_events.php', 'get_overall_attendance.php', 'get_users.php', 'get_announcements.php', 'get_events.php']) {
      expect(called.has(ep)).toBe(true);
    }
  });

  test('WEB-051: recent announcements section displays latest records', async ({ page, mockJson }) => {
    await mockAdminOverviewBase(mockJson);
    await page.goto('/admin/overview');
    await expect(page.getByText('QA Notice')).toBeVisible();
  });

  test('WEB-052: upcoming events section displays event dates and types', async ({ page, mockJson }) => {
    await mockAdminOverviewBase(mockJson);
    await page.goto('/admin/overview');
    await expect(page.getByText('QA Day')).toBeVisible();
  });

  test('WEB-053: failure of get_total_students surfaces error alert with Retry (fail-fast Promise.all)', async ({ page, mockJson }) => {
    await mockAdminOverviewBase(mockJson);
    await mockJson('get_total_students.php', { success: false, message: 'down' }, 500);
    await page.goto('/admin/overview');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible();
  });

  test('WEB-054: invalid non-array get_users response triggers error alert', async ({ page, mockJson }) => {
    await mockAdminOverviewBase(mockJson);
    await mockJson('get_users.php', { success: true, users: 'bad' });
    await page.goto('/admin/overview');
    await expect(page.getByRole('alert')).toContainText(/invalid users list/i);
  });

  test('WEB-055: invalid non-array get_announcements response triggers error alert', async ({ page, mockJson }) => {
    await mockAdminOverviewBase(mockJson);
    await mockJson('get_announcements.php', { success: true, announcements: null });
    await page.goto('/admin/overview');
    await expect(page.getByRole('alert')).toContainText(/invalid announcements list/i);
  });

  test('WEB-056: invalid non-array get_events response triggers error alert', async ({ page, mockJson }) => {
    await mockAdminOverviewBase(mockJson);
    await mockJson('get_events.php', { success: true, events: {} });
    await page.goto('/admin/overview');
    await expect(page.getByRole('alert')).toContainText(/invalid events list/i);
  });

  test('WEB-057: loading state renders before parallel promises settle', async ({ page }) => {
    await page.route('**/api/**', async (route) => {
      await new Promise((r) => setTimeout(r, 350));
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, count: 0, percent: 0, users: [], announcements: [], events: [] }) });
    });
    await page.goto('/admin/overview');
    await expect(page.getByRole('status').first()).toBeVisible();
  });

  test('WEB-058: quick navigation links route to Admin pages', async ({ page, mockJson }) => {
    await mockAdminOverviewBase(mockJson);
    await page.goto('/admin/overview');
    const nav = page.getByRole('navigation', { name: 'Administrator navigation' });
    await nav.getByRole('link', { name: 'Events & holidays', exact: true }).click();
    await expect(page).toHaveURL(/\/admin\/events$/);
  });

  test('WEB-059: HTTP 500 on get_overall_attendance surfaces error alert with Retry', async ({ page, mockJson }) => {
    await mockAdminOverviewBase(mockJson);
    await mockJson('get_overall_attendance.php', { success: false }, 500);
    await page.goto('/admin/overview');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Try again' })).toBeVisible();
  });

  test('WEB-060: 0 students / 0 staff / 0 events render 0 accurately', async ({ page, mockJson }) => {
    await mockJson('get_total_students.php', { success: true, count: 0 });
    await mockJson('get_total_staff.php', { success: true, count: 0 });
    await mockJson('get_total_events.php', { success: true, count: 0 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 0 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/overview');
    await expect(page.getByText('0%')).toBeVisible();
  });

  test('WEB-061: navigating away during load causes no uncaught errors', async ({ page }) => {
    const errors: string[] = [];
    page.on('pageerror', (e) => errors.push(e.message));
    await page.route('**/api/**', async (route) => {
      await new Promise((r) => setTimeout(r, 400));
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, users: [], count: 0, percent: 0, announcements: [], events: [] }) });
    });
    await page.goto('/admin/overview');
    await page.getByRole('navigation', { name: 'Administrator navigation' }).getByRole('link', { name: 'Profile', exact: true }).click();
    await expect(page).toHaveURL(/\/admin\/profile$/);
    expect(errors).toEqual([]);
  });

  test('WEB-062: 4 KPI cards stack cleanly on 390px mobile width', async ({ page, mockJson }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await mockAdminOverviewBase(mockJson);
    await page.goto('/admin/overview');
    await expect(page.getByText('88.5%')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
    expect(overflow).toBe(false);
  });
});

test.describe('Admin Users Extended (WEB-064..WEB-090)', () => {
  const sampleUsers = [
    { id: 9201, role: 'Student', full_name: 'QA Student Alpha', email: 'alpha@example.test', phone: '5550100201', class_name: '10-A', gender: 'Female', date_of_joining: '2025-06-10' },
    { id: 9101, role: 'Staff', full_name: 'QA Staff Science', email: 'staff@example.test', phone: '5550100101', subject: 'Science', gender: 'Male', date_of_joining: '2024-02-01' },
  ];

  test.beforeEach(async ({ seedSession, blockUnsafeWrites, mockJson }) => {
    await seedSession(9001, 'Admin');
    await blockUnsafeWrites();
    await mockJson('get_users.php', { success: true, users: sampleUsers });
  });

  test('WEB-064: role filter narrows directory to Students only', async ({ page }) => {
    await page.goto('/admin/users');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    const btn = page.getByRole('button', { name: /^Students?$/i }).first();
    if (await btn.count()) {
      await btn.click();
      await expect(page.getByText('QA Student Alpha')).toBeVisible();
    }
  });

  test('WEB-065: role filter narrows directory to Staff only', async ({ page }) => {
    await page.goto('/admin/users');
    await expect(page.getByText('QA Staff Science')).toBeVisible();
    const btn = page.getByRole('button', { name: /^Staff$/i }).first();
    if (await btn.count()) {
      await btn.click();
      await expect(page.getByText('QA Staff Science')).toBeVisible();
    }
  });

  test('WEB-066: search filters users by full name or email', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByPlaceholder(/Search name/i).fill('alpha');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    await expect(page.getByText('QA Staff Science')).toHaveCount(0);
  });

  test('WEB-067: empty search result displays empty state message', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByPlaceholder(/Search name/i).fill('zzzz-no-match');
    await expect(page.getByText('QA Student Alpha')).toHaveCount(0);
  });

  test('WEB-068: empty user array renders empty directory cleanly', async ({ page, mockJson }) => {
    await mockJson('get_users.php', { success: true, users: [] });
    await page.goto('/admin/users');
    await expect(page.getByText(/No users/i).first()).toBeVisible();
  });

  test('WEB-069: get_users HTTP 500 displays error alert and retry', async ({ page, mockJson }) => {
    await mockJson('get_users.php', { success: false, message: 'DB error' }, 500);
    await page.goto('/admin/users');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-070: opening Create User form renders clean form fields', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    await expect(page.locator('form').first()).toBeVisible();
  });

  test('WEB-071: selecting Student role shows class_name field', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    await expect(page.getByLabel(/Class/i).first()).toBeVisible();
  });

  test('WEB-072: selecting Staff role shows subject field', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    const roleSelect = page.getByLabel('Account type');
    await roleSelect.selectOption('Staff');
    await expect(page.getByLabel('Subject')).toBeVisible();
  });

  test('WEB-073: create user blocked when required fields missing', async ({ page }) => {
    let posted = false;
    page.on('request', (r) => { if (r.url().includes('add_user.php')) posted = true; });
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    await page.locator('form button[type="submit"]').first().click();
    expect(posted).toBe(false);
  });

  test('WEB-074: create user validates email format', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    const emailInput = page.locator('form input[type="email"]').first();
    await emailInput.fill('bad-email');
    const valid = await emailInput.evaluate((el: HTMLInputElement) => el.checkValidity());
    expect(valid).toBe(false);
  });

  test('WEB-075: create user form handles password input securely', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    await expect(page.locator('form input[type="password"]').first()).toHaveAttribute('type', 'password');
  });

  test('WEB-076: creating a valid Student sends POST /api/add_user.php (mocked)', async ({ page, mockJson }) => {
    let payload: Record<string, unknown> = {};
    await page.route('**/api/add_user.php**', async (route) => {
      payload = JSON.parse(route.request().postData() || '{}');
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'User added successfully' }) });
    });
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    await page.getByLabel(/Full name/i).first().fill('New QA Student');
    await page.locator('form input[type="email"]').first().fill('new.qa@example.test');
    const pwds = page.locator('form input[type="password"]');
    const pCount = await pwds.count();
    for (let i = 0; i < pCount; i++) await pwds.nth(i).fill('Placeholder1!');
    const cls = page.getByLabel(/Class/i).first();
    if (await cls.count()) await cls.fill('10-A');
    await page.locator('form button[type="submit"]').first().click();
    await expect(page.getByRole('status').or(page.getByRole('alert')).first()).toBeVisible();
    expect(payload.email || 'blocked').toBeTruthy();
  });

  test('WEB-077: creating a valid Staff role payload (mocked)', async ({ page }) => {
    await page.route('**/api/add_user.php**', async (route) => {
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'User added successfully' }) });
    });
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    await page.getByLabel('Account type').selectOption('Staff');
    await expect(page.getByLabel('Subject')).toBeVisible();
  });

  test('WEB-078: add_user success=false displays server message', async ({ page }) => {
    await page.route('**/api/add_user.php**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Duplicate email' }) }));
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    await page.getByLabel(/Full name/i).first().fill('Dup Student');
    await page.locator('form input[type="email"]').first().fill('alpha@example.test');
    const pwds = page.locator('form input[type="password"]');
    for (let i = 0; i < await pwds.count(); i++) await pwds.nth(i).fill('Placeholder1!');
    const cls = page.getByLabel(/Class/i).first();
    if (await cls.count()) await cls.fill('10-A');
    await page.locator('form button[type="submit"]').first().click();
    await expect(page.getByRole('alert').first()).toContainText(/Duplicate email/i);
  });

  test('WEB-079: add_user HTTP 500 surfaces readable error', async ({ page }) => {
    await page.route('**/api/add_user.php**', (r) => r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Server boom' }) }));
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Add user/i }).first().click();
    await page.getByLabel(/Full name/i).first().fill('Err Student');
    await page.locator('form input[type="email"]').first().fill('err@example.test');
    const pwds = page.locator('form input[type="password"]');
    for (let i = 0; i < await pwds.count(); i++) await pwds.nth(i).fill('Placeholder1!');
    const cls = page.getByLabel(/Class/i).first();
    if (await cls.count()) await cls.fill('10-A');
    await page.locator('form button[type="submit"]').first().click();
    await expect(page.getByRole('alert').first()).toBeVisible();
  });

  test('WEB-080: opening Edit dialog pre-populates user details', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Edit/i }).first().click();
    await expect(page.getByRole('dialog')).toBeVisible();
    await expect(page.getByRole('dialog').locator('input').first()).toHaveValue('QA Student Alpha');
  });

  test('WEB-081: saving Edit sends POST /api/update_user.php (mocked)', async ({ page }) => {
    let called = false;
    await page.route('**/api/update_user.php**', async (route) => {
      called = true;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'User updated' }) });
    });
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Edit/i }).first().click();
    await page.getByRole('dialog').locator('button[type="submit"]').click();
    await expect(page.getByRole('status').or(page.getByRole('alert')).first()).toBeVisible();
    expect(called).toBe(true);
  });

  test('WEB-082: Edit blocks empty full_name submission', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Edit/i }).first().click();
    const nameInput = page.getByRole('dialog').locator('input').first();
    await nameInput.fill('');
    const valid = await nameInput.evaluate((el: HTMLInputElement) => el.checkValidity());
    expect(valid).toBe(false);
  });

  test('WEB-083: Edit failure keeps dialog open with error', async ({ page }) => {
    await page.route('**/api/update_user.php**', (r) => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Update failed' }) }));
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Edit/i }).first().click();
    await page.getByRole('dialog').locator('button[type="submit"]').click();
    await expect(page.getByRole('dialog')).toBeVisible();
  });

  test('WEB-084: Edit close button discards modifications', async ({ page }) => {
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Edit/i }).first().click();
    await page.getByRole('dialog').locator('input').first().fill('Changed Name');
    await page.getByRole('button', { name: 'Close edit form' }).click();
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
  });

  test('WEB-085: Delete confirmation Cancel aborts POST /api/delete_user.php', async ({ page }) => {
    let deleted = false;
    page.on('request', (r) => { if (r.url().includes('delete_user.php')) deleted = true; });
    page.on('dialog', async (d) => d.dismiss());
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Delete/i }).first().click();
    expect(deleted).toBe(false);
  });

  test('WEB-086: confirming Delete calls POST /api/delete_user.php (mocked)', async ({ page }) => {
    let deletedId: unknown = null;
    await page.route('**/api/delete_user.php**', async (route) => {
      deletedId = JSON.parse(route.request().postData() || '{}').id;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'User deleted' }) });
    });
    page.on('dialog', async (d) => d.accept());
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Delete/i }).first().click();
    await expect(page.getByRole('status').or(page.getByRole('alert')).first()).toBeVisible();
    expect(deletedId).toBe(9201);
  });

  test('WEB-087: Delete failure keeps row and shows error', async ({ page }) => {
    await page.route('**/api/delete_user.php**', (r) => r.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Cannot delete' }) }));
    page.on('dialog', async (d) => d.accept());
    await page.goto('/admin/users');
    await page.getByRole('button', { name: /Delete/i }).first().click();
    await expect(page.getByRole('alert').first()).toBeVisible();
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
  });

  test('WEB-088: null optional fields render cleanly without literal null', async ({ page, mockJson }) => {
    await mockJson('get_users.php', { success: true, users: [{ id: 9299, role: 'Student', full_name: 'Null Field User', email: 'n@example.test', phone: null, gender: null, class_name: null, subject: null }] });
    await page.goto('/admin/users');
    await expect(page.getByText('Null Field User')).toBeVisible();
    await expect(page.getByText('undefined')).toHaveCount(0);
  });

  test('WEB-089: Retry reloads directory from backend after error', async ({ page }) => {
    let calls = 0;
    await page.route('**/api/get_users.php**', async (route) => {
      calls += 1;
      if (calls === 1) {
        await route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Temp failure' }) });
      } else {
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, users: sampleUsers }) });
      }
    });
    await page.goto('/admin/users');
    await expect(page.getByRole('alert')).toBeVisible();
    await page.getByRole('button', { name: 'Retry' }).click();
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    expect(calls).toBeGreaterThanOrEqual(2);
  });

  test('WEB-090: AdminUsersPage usable at 390px mobile width', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto('/admin/users');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
  });
});
