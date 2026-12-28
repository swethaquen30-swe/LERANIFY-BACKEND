import { expect, type Page } from '@playwright/test';
import { BasePage } from './BasePage';

export class AdminPage extends BasePage {
  constructor(page: Page) {
    super(page);
  }

  async openOverview(): Promise<void> {
    await this.goto('/admin/overview');
  }

  async openUsers(): Promise<void> {
    await this.goto('/admin/users');
  }

  async openAnnouncements(): Promise<void> {
    await this.goto('/admin/announcements');
  }

  async openEvents(): Promise<void> {
    await this.goto('/admin/events');
  }

  async openFees(): Promise<void> {
    await this.goto('/admin/fees');
  }

  async openProfile(): Promise<void> {
    await this.goto('/admin/profile');
  }

  async expectKpiVisible(label: string): Promise<void> {
    await expect(this.page.getByText(label, { exact: false })).toBeVisible();
  }
}
