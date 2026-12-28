import { BasePage } from './BasePage';
import type { Page } from '@playwright/test';

export class StudentPage extends BasePage {
  constructor(page: Page) {
    super(page);
  }

  async openOverview(): Promise<void> { await this.goto('/student/overview'); }
  async openClasses(): Promise<void> { await this.goto('/student/subjects'); }
  async openMaterials(): Promise<void> { await this.goto('/student/materials'); }
  async openQuiz(): Promise<void> { await this.goto('/student/quiz'); }
  async openAnnouncements(): Promise<void> { await this.goto('/student/announcements'); }
  async openNotifications(): Promise<void> { await this.goto('/student/notifications'); }
  async openCommunity(): Promise<void> { await this.goto('/student/community'); }
  async openProfile(): Promise<void> { await this.goto('/student/profile'); }
}
