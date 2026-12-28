import { expect, type Page } from '@playwright/test';
import { BasePage } from './BasePage';

export class LoginPage extends BasePage {
  constructor(page: Page) {
    super(page);
  }

  async open(): Promise<void> {
    await this.goto('/login');
  }

  async selectRole(label: 'Administrator' | 'Staff' | 'Student'): Promise<void> {
    await this.page.getByRole('button', { name: label, exact: true }).click();
  }

  async signIn(email: string, password: string, role: 'Administrator' | 'Staff' | 'Student'): Promise<void> {
    await this.selectRole(role);
    await this.page.getByLabel('Email address').fill(email);
    await this.page.getByLabel('Password', { exact: true }).fill(password);
    await this.page.getByRole('button', { name: 'Sign in' }).click();
  }

  async expectAlert(text: string | RegExp): Promise<void> {
    await expect(this.page.getByRole('alert')).toContainText(text);
  }
}
