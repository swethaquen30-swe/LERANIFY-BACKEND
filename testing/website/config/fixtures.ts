import { test as base, expect, type Page } from '@playwright/test';

export type RoleName = 'Admin' | 'Staff' | 'Student';

const WRITE_ENDPOINTS = [
  'add_user.php',
  'update_user.php',
  'delete_user.php',
  'add_fee.php',
  'add_event.php',
  'add_announcement.php',
  'reset_password.php',
  'submit_attendance.php',
  'upload_study_material.php',
  'delete_study_material.php',
  'send_message.php',
  'start_quiz.php',
  'submit_quiz.php',
  'get_my_class.php',
];

export interface LearnifyFixtures {
  seedSession: (userId: number, role: RoleName) => Promise<void>;
  blockUnsafeWrites: () => Promise<void>;
  mockJson: (endpoint: string, body: unknown, status?: number) => Promise<void>;
}

/**
 * Reusable fixtures protecting the live Learnify database by blocking
 * mutating endpoints unless ALLOW_STAGING_WRITES=true is explicitly set.
 */
export const test = base.extend<LearnifyFixtures>({
  seedSession: async ({ page }: { page: Page }, use) => {
    await use(async (userId: number, role: RoleName) => {
      await page.addInitScript(
        ([id, r]) => {
          window.localStorage.setItem('learnify_session', JSON.stringify({ user_id: id, role: r }));
        },
        [userId, role] as const,
      );
    });
  },

  blockUnsafeWrites: async ({ page }: { page: Page }, use) => {
    await use(async () => {
      const mockOnly = process.env.API_MOCK_MODE === 'true';
      const allowWrites = process.env.ALLOW_STAGING_WRITES === 'true';
      if (allowWrites && !mockOnly) return;
      await page.route('**/api/**', async (route) => {
        const url = route.request().url();
        if (mockOnly) {
          await route.fulfill({
            status: 503,
            contentType: 'application/json',
            body: JSON.stringify({
              success: false,
              message: `Blocked by QA mock-mode guard: unmocked API call prevented (${url.split('?')[0]}).`,
            }),
          });
          return;
        }
        if (WRITE_ENDPOINTS.some((ep) => url.includes(ep))) {
          await route.fulfill({
            status: 403,
            contentType: 'application/json',
            body: JSON.stringify({
              success: false,
              message: 'Blocked by QA safety guard: live write operations are disabled.',
            }),
          });
          return;
        }
        await route.continue();
      });
    });
  },

  mockJson: async ({ page }: { page: Page }, use) => {
    await use(async (endpoint: string, body: unknown, status = 200) => {
      await page.route(`**/api/${endpoint}**`, async (route) => {
        await route.fulfill({
          status,
          contentType: 'application/json',
          body: JSON.stringify(body),
        });
      });
    });
  },
});

export { expect };
