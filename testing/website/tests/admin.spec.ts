import { test, expect } from '../config/fixtures';
import { AdminPage } from '../pages/AdminPage';

test.describe('Admin Workspace (WEB-049..WEB-148)', () => {
  test.beforeEach(async ({ seedSession, blockUnsafeWrites }) => {
    await seedSession(9001, 'Admin');
    await blockUnsafeWrites();
  });

  test('WEB-049: Admin overview renders KPI StatCards from API', async ({ page, mockJson }) => {
    await mockJson('get_total_students.php', { success: true, count: 120 });
    await mockJson('get_total_staff.php', { success: true, count: 18 });
    await mockJson('get_total_events.php', { success: true, count: 9 });
    await mockJson('get_overall_attendance.php', { success: true, percent: 87.5 });
    await mockJson('get_users.php', { success: true, users: [] });
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('get_events.php', { success: true, events: [] });

    const admin = new AdminPage(page);
    await admin.openOverview();
    await admin.expectKpiVisible('Total students');
    await expect(page.getByText('120')).toBeVisible();
  });

  test('WEB-063: Admin users directory renders mocked rows', async ({ page, mockJson }) => {
    await mockJson('get_users.php', {
      success: true,
      users: [
        { id: 9201, role: 'Student', full_name: 'QA Student Alpha', email: 'qa.student.alpha@example.test', class_name: '10-A' },
      ],
    });
    const admin = new AdminPage(page);
    await admin.openUsers();
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
  });

  test('WEB-091 & WEB-108: Announcements load and escape XSS probes', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', {
      success: true,
      announcements: [
        { id: 1, title: 'XSS Check', message: '<script>alert(1)</script>', send_to: 'Both', is_scheduled: 0, created_at: '2026-01-15 09:00:00' },
      ],
    });
    let alerted = false;
    page.on('dialog', async (d) => { alerted = true; await d.dismiss(); });
    const admin = new AdminPage(page);
    await admin.openAnnouncements();
    await expect(page.getByText('<script>alert(1)</script>')).toBeVisible();
    expect(alerted).toBe(false);
  });

  test('WEB-109: AdminEventsPage displays mocked Event and Holiday records', async ({ page, mockJson }) => {
    await mockJson('get_events.php', {
      success: true,
      events: [
        { id: 1, title: 'QA Science Exhibition', description: 'Synthetic', event_date: '2027-02-14', type: 'Event' },
        { id: 2, title: 'QA Founders Holiday', description: 'Synthetic', event_date: '2027-03-01', type: 'Holiday' },
      ],
    });
    const admin = new AdminPage(page);
    await admin.openEvents();
    await expect(page.getByText('QA Science Exhibition')).toBeVisible();
    await expect(page.getByText('QA Founders Holiday')).toBeVisible();
  });

  test('WEB-125: AdminFeesPage displays mocked fee rows without edit/delete actions', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', {
      success: true,
      fees: [
        { id: 1, student_name: 'QA Student Alpha', total_amount: 15000, pending_amount: 5000, status: 'Pending' },
      ],
    });
    const admin = new AdminPage(page);
    await admin.openFees();
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
    await expect(page.getByRole('button', { name: /delete fee|mark paid/i })).toHaveCount(0);
  });

  test('WEB-142: AdminProfilePage rejects mismatched account payload', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9201, role: 'Student', full_name: 'Wrong Account', email: 'wrong@example.test' },
    });
    const admin = new AdminPage(page);
    await admin.openProfile();
    await expect(page.getByRole('alert')).toContainText(/did not return the signed-in administrator/i);
  });
});
