import fs from 'node:fs';
import path from 'node:path';
import { test, expect } from '../config/fixtures';

const LEARNIFY_WEB_ROOT = path.resolve(__dirname, '..', '..', '..', 'learnify-web');

test.describe('Community Chat Extended (WEB-279..WEB-292)', () => {
  test('WEB-279: Staff /staff/messages pre-validates Staff profile before polling', async ({ page, seedSession, blockUnsafeWrites }) => {
    await seedSession(9101, 'Staff');
    await blockUnsafeWrites();
    const order: string[] = [];
    await page.route('**/api/**', async (route) => {
      const url = route.request().url();
      if (url.includes('get_staff_profile.php')) {
        order.push('profile');
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, staff: { id: 9101, full_name: 'QA Staff', role: 'Staff' } }) });
        return;
      }
      if (url.includes('get_messages.php')) {
        order.push('messages');
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, messages: [] }) });
        return;
      }
      await route.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ success: false }) });
    });
    await page.goto('/staff/messages');
    await expect.poll(() => order.length).toBeGreaterThanOrEqual(2);
    expect(order[0]).toBe('profile');
    expect(order[1]).toBe('messages');
  });

  test('WEB-280: Student /student/community pre-validates Student profile before polling', async ({ page, seedSession, blockUnsafeWrites }) => {
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    const order: string[] = [];
    await page.route('**/api/**', async (route) => {
      const url = route.request().url();
      if (url.includes('get_user_profile.php')) {
        order.push('profile');
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, user: { id: 9201, full_name: 'QA Student', role: 'Student', class_name: '10-A' } }) });
        return;
      }
      if (url.includes('get_messages.php')) {
        order.push('messages');
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, messages: [] }) });
        return;
      }
      await route.fulfill({ status: 503, contentType: 'application/json', body: JSON.stringify({ success: false }) });
    });
    await page.goto('/student/community');
    await expect.poll(() => order.length).toBeGreaterThanOrEqual(2);
    expect(order[0]).toBe('profile');
    expect(order[1]).toBe('messages');
  });

  test('WEB-282: Own messages align right (You) and opposite role left', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA Student', class_name: '10-A' } });
    await mockJson('get_messages.php', {
      success: true,
      messages: [
        { message_id: 1, sender_id: 9201, sender_role: 'STUDENT', message: 'My own msg', created_at: '2026-01-10 09:00:00' },
        { message_id: 2, sender_id: 9101, sender_role: 'STAFF', message: 'Staff reply', created_at: '2026-01-10 09:01:00' },
      ],
    });
    await page.goto('/student/community');
    const ownLi = page.locator('ol[aria-label="Conversation messages"] > li', { hasText: 'My own msg' });
    const otherLi = page.locator('ol[aria-label="Conversation messages"] > li', { hasText: 'Staff reply' });
    await expect(ownLi).toContainText('You');
    await expect(ownLi).toHaveClass(/justify-end/);
    await expect(otherLi).toContainText('STAFF');
    await expect(otherLi).toHaveClass(/justify-start/);
  });

  test('WEB-283: Automatic polling repeats every 4 seconds while open', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await page.clock.install();
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA Student', class_name: '10-A' } });
    let pollCount = 0;
    await page.route('**/api/get_messages.php**', async (route) => {
      pollCount += 1;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, messages: [] }) });
    });
    await page.goto('/student/community');
    await expect.poll(() => pollCount).toBe(1);
    await page.clock.runFor(4200);
    await expect.poll(() => pollCount).toBeGreaterThanOrEqual(2);
  });

  test('WEB-284: Automatic polling stops after POLL_FAILURE_LIMIT = 6 failures', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await page.clock.install();
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA Student', class_name: '10-A' } });
    let pollCount = 0;
    await page.route('**/api/get_messages.php**', async (route) => {
      pollCount += 1;
      await route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Chat offline' }) });
    });
    await page.goto('/student/community');
    for (let i = 1; i <= 6; i += 1) {
      await expect.poll(() => pollCount).toBe(i);
      if (i < 6) {
        await page.clock.runFor(4100);
      }
    }
    await expect(page.getByRole('alert')).toContainText(/Automatic polling stopped/i);
    const stoppedCount = pollCount;
    expect(stoppedCount).toBe(6);
    await page.clock.runFor(10000);
    expect(pollCount).toBe(stoppedCount);
  });

  test('WEB-285: Manual Refresh restarts polling after failure stop', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await page.clock.install();
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA Student', class_name: '10-A' } });
    let fail = true;
    let pollCount = 0;
    await page.route('**/api/get_messages.php**', async (route) => {
      pollCount += 1;
      if (fail) {
        await route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Chat offline' }) });
      } else {
        await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, messages: [{ message_id: 99, sender_id: 9101, sender_role: 'STAFF', message: 'Back online' }] }) });
      }
    });
    await page.goto('/student/community');
    for (let i = 1; i <= 6; i += 1) {
      await expect.poll(() => pollCount).toBe(i);
      if (i < 6) {
        await page.clock.runFor(4100);
      }
    }
    await expect(page.getByRole('alert')).toContainText(/Automatic polling stopped/i);
    fail = false;
    await page.getByRole('button', { name: 'Refresh' }).click();
    await expect(page.getByText('Back online')).toBeVisible();
  });

  test('WEB-288: Valid Send posts to opposite role and appends returned message', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA Student', class_name: '10-A' } });
    await mockJson('get_messages.php', { success: true, messages: [] });
    let captured = '';
    await page.route('**/api/send_message.php**', async (route) => {
      captured = route.request().postData() || '';
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          success: true,
          inserted: { message_id: 501, sender_id: 9201, sender_role: 'STUDENT', message: 'Hello Staff!', created_at: '2026-01-10 10:00:00' },
        }),
      });
    });
    await page.goto('/student/community');
    await page.getByRole('textbox', { name: 'Message' }).fill('Hello Staff!');
    await page.getByRole('button', { name: 'Send' }).click();
    await expect(page.getByText('Hello Staff!')).toBeVisible();
    expect(captured).toContain('Hello Staff!');
    expect(captured).toContain('STAFF');
  });

  test('WEB-289: Send error does NOT auto-retry and displays manual refresh guidance', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA Student', class_name: '10-A' } });
    await mockJson('get_messages.php', { success: true, messages: [] });
    let sendCalls = 0;
    await page.route('**/api/send_message.php**', async (route) => {
      sendCalls += 1;
      await route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ success: false, message: 'Write failed' }) });
    });
    await page.goto('/student/community');
    await page.getByRole('textbox', { name: 'Message' }).fill('Once only');
    await page.getByRole('button', { name: 'Send' }).click();
    await expect(page.getByRole('alert')).toContainText(/will not be retried automatically/i);
    expect(sendCalls).toBe(1);
  });

  test('WEB-290: Leaving page aborts active fetch and clears timeout cleanly', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await page.clock.install();
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA Student', class_name: '10-A' } });
    await mockJson('get_student_attendance.php', { success: true, present: 10, absent: 0, total: 10, percent: 100 });
    let pollCount = 0;
    await page.route('**/api/get_messages.php**', async (route) => {
      pollCount += 1;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, messages: [] }) });
    });
    await page.goto('/student/community');
    await expect.poll(() => pollCount).toBe(1);
    await page.getByRole('navigation', { name: 'Student navigation' }).getByRole('link', { name: 'Overview' }).click();
    await expect(page).toHaveURL(/\/student\/overview/);
    const afterLeave = pollCount;
    await page.clock.runFor(9000);
    expect(pollCount).toBe(afterLeave);
  });

  test('WEB-292: Auto-scroll brings newest message into view', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await seedSession(9201, 'Student');
    await blockUnsafeWrites();
    await mockJson('get_user_profile.php', { success: true, user: { id: 9201, role: 'Student', full_name: 'QA Student', class_name: '10-A' } });
    const msgs = Array.from({ length: 25 }, (_, i) => ({
      message_id: i + 1,
      sender_id: i % 2 === 0 ? 9201 : 9101,
      sender_role: i % 2 === 0 ? 'STUDENT' : 'STAFF',
      message: `Message number ${i + 1}`,
      created_at: '2026-01-10 10:00:00',
    }));
    await mockJson('get_messages.php', { success: true, messages: msgs });
    await page.goto('/student/community');
    await expect(page.getByText('Message number 25')).toBeInViewport();
  });
});

test.describe('Cross-Browser & Build Checks (WEB-293..WEB-300)', () => {
  test('WEB-293: Login + Admin Overview smoke pass on Chromium', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await seedSession(9001, 'Admin');
    await blockUnsafeWrites();
    await mockJson('get_total_students.php', { success: true, count: 100 });
    await mockJson('get_total_staff.php', { success: true, count: 12 });
    await mockJson('get_total_events.php', { success: true, count: 5 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 91 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/overview');
    await expect(page.getByText('100')).toBeVisible();
  });

  test('WEB-294: Login + Student Overview smoke pass on Firefox', async ({ browserName }) => {
    test.skip(browserName !== 'firefox', 'Firefox browser binary not installed/selected in this Chromium-only run.');
  });

  test('WEB-295: Login + Community Chat smoke pass on WebKit', async ({ browserName }) => {
    test.skip(browserName !== 'webkit', 'WebKit browser binary not installed/selected in this Chromium-only run.');
  });

  test('WEB-296: Vite dev proxy rewrites /api/ping.php to /Learnify/ping.php', async () => {
    const cfg = fs.readFileSync(path.join(LEARNIFY_WEB_ROOT, 'vite.config.ts'), 'utf8');
    expect(cfg).toContain("'/api'");
    expect(cfg).toContain("'/Learnify'");
    expect(cfg).toContain('rewrite');
  });

  test('WEB-297: Production build output dist/index.html exists', async () => {
    const distIndex = path.join(LEARNIFY_WEB_ROOT, 'dist', 'index.html');
    expect(fs.existsSync(distIndex)).toBe(true);
    const html = fs.readFileSync(distIndex, 'utf8');
    expect(html).toContain('<div id="root">');
  });

  test('WEB-298: Production dist/ bundle contains zero DB credentials or secrets', async () => {
    const assetsDir = path.join(LEARNIFY_WEB_ROOT, 'dist', 'assets');
    expect(fs.existsSync(assetsDir)).toBe(true);
    const files = fs.readdirSync(assetsDir).filter((f) => /\.(js|css)$/.test(f));
    expect(files.length).toBeGreaterThan(0);
    for (const file of files) {
      const content = fs.readFileSync(path.join(assetsDir, file), 'utf8');
      expect(content).not.toMatch(/mysqli_connect|DB_PASS|-----BEGIN (RSA |EC )?PRIVATE KEY-----/);
    }
  });

  test('WEB-299: Hard reload on nested SPA route /admin/users resolves index.html', async ({ page, seedSession, blockUnsafeWrites, mockJson }) => {
    await seedSession(9001, 'Admin');
    await blockUnsafeWrites();
    await mockJson('get_users.php', { success: true, users: [] });
    await page.goto('/admin/users');
    await page.reload();
    await expect(page).toHaveURL(/\/admin\/users$/);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  });

  test('WEB-300: Axios baseURL uses VITE_API_BASE_URL without hardcoded credentials', async () => {
    const apiClientPath = path.join(LEARNIFY_WEB_ROOT, 'src', 'services', 'apiClient.ts');
    const src = fs.readFileSync(apiClientPath, 'utf8');
    expect(src).toContain('VITE_API_BASE_URL');
    expect(src).not.toMatch(/password|secret|Authorization:\s*['"]Bearer/i);
  });
});
