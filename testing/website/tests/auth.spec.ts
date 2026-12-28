import { test, expect } from '../config/fixtures';
import { LoginPage } from '../pages/LoginPage';

test.describe('Authentication & Route Guards (WEB-001..WEB-034)', () => {
  test.beforeEach(async ({ blockUnsafeWrites }) => {
    await blockUnsafeWrites();
  });

  test('WEB-001: unauthenticated root redirects to /login', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveURL(/\/login$/);
  });

  test('WEB-002: signed-in Admin root redirects to /admin/overview', async ({ page, seedSession }) => {
    await seedSession(9001, 'Admin');
    await page.goto('/');
    await expect(page).toHaveURL(/\/admin\/overview$/);
  });

  test('WEB-003: signed-in Staff root redirects to /staff/overview', async ({ page, seedSession }) => {
    await seedSession(9101, 'Staff');
    await page.goto('/');
    await expect(page).toHaveURL(/\/staff\/overview$/);
  });

  test('WEB-004: signed-in Student root redirects to /student/overview', async ({ page, seedSession }) => {
    await seedSession(9201, 'Student');
    await page.goto('/');
    await expect(page).toHaveURL(/\/student\/overview$/);
  });

  test('WEB-005: visiting /login while signed in redirects back to overview', async ({ page, seedSession }) => {
    await seedSession(9201, 'Student');
    await page.goto('/login');
    await expect(page).toHaveURL(/\/student\/overview$/);
  });

  test('WEB-008: Student cannot navigate to /admin/overview', async ({ page, seedSession }) => {
    await seedSession(9201, 'Student');
    await page.goto('/admin/overview');
    await expect(page).toHaveURL(/\/student\/overview$/);
  });

  test('WEB-009: Staff cannot navigate to /student/quiz', async ({ page, seedSession }) => {
    await seedSession(9101, 'Staff');
    await page.goto('/student/quiz');
    await expect(page).toHaveURL(/\/staff\/overview$/);
  });

  test('WEB-012: corrupted localStorage session displays recovery notice', async ({ page }) => {
    await page.addInitScript(() => window.localStorage.setItem('learnify_session', '{bad-json'));
    await page.goto('/login');
    await expect(page.getByRole('status')).toContainText(/invalid|could not be read/i);
  });

  test('WEB-013: negative user_id in localStorage triggers invalid session notice', async ({ page }) => {
    await page.addInitScript(() => window.localStorage.setItem('learnify_session', JSON.stringify({ user_id: -5, role: 'Student' })));
    await page.goto('/login');
    await expect(page.getByRole('status')).toContainText(/invalid/i);
  });

  test('WEB-016: Student role button defaults to aria-pressed=true', async ({ page }) => {
    const login = new LoginPage(page);
    await login.open();
    await expect(page.getByRole('button', { name: 'Student', exact: true })).toHaveAttribute('aria-pressed', 'true');
    await expect(page.getByRole('button', { name: 'Administrator', exact: true })).toHaveAttribute('aria-pressed', 'false');
  });

  test('WEB-018: password visibility toggle flips input type', async ({ page }) => {
    const login = new LoginPage(page);
    await login.open();
    const pwd = page.getByLabel('Password', { exact: true });
    await pwd.fill('placeholder');
    await expect(pwd).toHaveAttribute('type', 'password');
    await page.getByRole('button', { name: 'Show password' }).click();
    await expect(pwd).toHaveAttribute('type', 'text');
    await page.getByRole('button', { name: 'Hide password' }).click();
    await expect(pwd).toHaveAttribute('type', 'password');
  });

  test('WEB-029: mismatched login role response is rejected safely', async ({ page, mockJson }) => {
    await mockJson('login.php', { status: true, user_id: 9201, role: 'Student' });
    const login = new LoginPage(page);
    await login.open();
    await login.signIn('qa.student@example.test', 'placeholder', 'Administrator');
    await login.expectAlert(/did not match/i);
  });

  test('WEB-033: ResetPasswordPage refuses insecure email-only reset', async ({ page }) => {
    await page.goto('/reset-password');
    await expect(page.getByRole('heading', { name: /Password reset unavailable/i })).toBeVisible();
    await expect(page.locator('input')).toHaveCount(0);
  });

  test('WEB-034: Back to sign in returns to /login', async ({ page }) => {
    await page.goto('/reset-password');
    await page.getByRole('link', { name: /Back to sign in/i }).click();
    await expect(page).toHaveURL(/\/login$/);
  });
});
