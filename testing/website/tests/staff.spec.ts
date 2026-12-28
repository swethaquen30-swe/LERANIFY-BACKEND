import { test, expect } from '../config/fixtures';
import { StaffPage } from '../pages/StaffPage';

test.describe('Staff Workspace (WEB-149..WEB-210)', () => {
  test.beforeEach(async ({ seedSession, blockUnsafeWrites }) => {
    await seedSession(9101, 'Staff');
    await blockUnsafeWrites();
  });

  test('WEB-149: Staff overview loads student count', async ({ page, mockJson }) => {
    await mockJson('get_total_students.php', { success: true, count: 95 });
    const staff = new StaffPage(page);
    await staff.openOverview();
    await expect(page.getByText('95')).toBeVisible();
  });

  test('WEB-154: Staff profile loads read-only details', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', {
      success: true,
      staff: { id: 9101, role: 'Staff', full_name: 'QA Staff Science', email: 'qa.staff.science@example.test', phone: '5550100101', subject: 'Science' },
    });
    const staff = new StaffPage(page);
    await staff.openProfile();
    await expect(page.getByText('QA Staff Science')).toBeVisible();
  });

  test('WEB-161: Staff attendance loads class options from student roster', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', {
      success: true,
      staff: { id: 9101, role: 'Staff', full_name: 'QA Staff Science', email: 'qa.staff@example.test' },
    });
    await mockJson('get_students_for_attendance.php', {
      success: true,
      students: [{ id: 9201, full_name: 'QA Student Alpha', class_name: '10-A' }],
    });
    await mockJson('get_class_attendance.php', { success: true, attendance: [] });
    const staff = new StaffPage(page);
    await staff.openAttendance();
    const classSelect = page.getByRole('combobox', { name: 'Class' });
    await expect(classSelect).toBeVisible();
    await expect(classSelect).toBeEnabled();
    await expect(classSelect.locator('option', { hasText: '10-A' })).toHaveCount(1);
    await classSelect.selectOption('10-A');
    await expect(page.getByText('QA Student Alpha')).toBeVisible();
  });

  test('WEB-202: Staff notifications deduplicate matching IDs across sources', async ({ page, mockJson }) => {
    await mockJson('get_staff_profile.php', {
      success: true,
      staff: { id: 9101, role: 'Staff', full_name: 'QA Staff Science', email: 'qa.staff@example.test' },
    });
    await mockJson('get_staff_notifications.php', {
      success: true,
      notifications: [{ id: 42, title: 'Shared Notice', message: 'Dedup test', created_at: '2026-01-15 09:00:00' }],
    });
    await mockJson('get_announcements.php', {
      success: true,
      announcements: [{ id: 42, title: 'Shared Notice', message: 'Dedup test', send_to: 'Staff', created_at: '2026-01-15 09:00:00' }],
    });
    const staff = new StaffPage(page);
    await staff.openNotifications();
    await expect(page.getByText('Shared Notice')).toHaveCount(1);
  });
});
