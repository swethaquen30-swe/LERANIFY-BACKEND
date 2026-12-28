import { test, expect } from '../config/fixtures';
import { CommunityChatPage } from '../pages/CommunityChatPage';

test.describe('Shared Community Chat (WEB-279..WEB-292)', () => {
  test.beforeEach(async ({ blockUnsafeWrites }) => {
    await blockUnsafeWrites();
  });

  test('WEB-281 & WEB-291: deduplicates IDs and escapes XSS probes safely', async ({ page, seedSession, mockJson }) => {
    await seedSession(9201, 'Student');
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9201, role: 'Student', full_name: 'QA Student Alpha', email: 'qa@example.test', class_name: '10-A' },
    });
    await mockJson('get_messages.php', {
      success: true,
      messages: [
        { message_id: 5002, sender_id: 9101, sender_role: 'STAFF', message: '<img src=x onerror=alert(1)>', created_at: '2026-01-15 10:02:00' },
        { message_id: 5001, sender_id: 9201, sender_role: 'STUDENT', message: 'Hello Staff', created_at: '2026-01-15 10:00:00' },
        { message_id: 5001, sender_id: 9201, sender_role: 'STUDENT', message: 'Hello Staff', created_at: '2026-01-15 10:00:00' },
      ],
    });

    let dialogTriggered = false;
    page.on('dialog', async (d) => {
      dialogTriggered = true;
      await d.dismiss();
    });

    const chat = new CommunityChatPage(page);
    await chat.goto('/student/community');
    await chat.expectMessageText('Hello Staff');
    await expect(page.getByText('Hello Staff')).toHaveCount(1);
    await expect(page.getByText('<img src=x onerror=alert(1)>')).toBeVisible();
    expect(dialogTriggered).toBe(false);
  });

  test('WEB-287: whitespace-only draft keeps Send button disabled', async ({ page, seedSession, mockJson }) => {
    await seedSession(9201, 'Student');
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9201, role: 'Student', full_name: 'QA Student Alpha', email: 'qa@example.test', class_name: '10-A' },
    });
    await mockJson('get_messages.php', { success: true, messages: [] });
    await page.goto('/student/community');
    const composer = page.getByRole('textbox', { name: 'Message' });
    await composer.fill('   ');
    await expect(page.getByRole('button', { name: /Send/i })).toBeDisabled();
  });

  test('WEB-286: stale session ("User not found") disables composer', async ({ page, seedSession, mockJson }) => {
    await seedSession(822, 'Student');
    await mockJson('get_user_profile.php', { success: false, message: 'User not found' });
    await page.goto('/student/community');
    await expect(page.getByRole('button', { name: /Sign out and sign in again/i })).toBeVisible();
    await expect(page.getByRole('textbox', { name: 'Message' })).toBeDisabled();
  });
});
