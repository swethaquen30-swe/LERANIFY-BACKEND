import { BasePage } from './BasePage';
import type { Page } from '@playwright/test';

export class StaffPage extends BasePage {
  constructor(page: Page) {
    super(page);
  }

  async openOverview(): Promise<void> { await this.goto('/staff/overview'); }
  async openAttendance(): Promise<void> { await this.goto('/staff/attendance'); }
  async openMaterials(): Promise<void> { await this.goto('/staff/materials'); }
  async openNotifications(): Promise<void> { await this.goto('/staff/notifications'); }
  async openMessages(): Promise<void> { await this.goto('/staff/messages'); }
  async openProfile(): Promise<void> { await this.goto('/staff/profile'); }
}
