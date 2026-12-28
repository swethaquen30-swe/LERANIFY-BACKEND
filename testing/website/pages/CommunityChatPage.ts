import { expect, type Page } from '@playwright/test';
import { BasePage } from './BasePage';

export class CommunityChatPage extends BasePage {
  constructor(page: Page) {
    super(page);
  }

  async expectMessageText(text: string): Promise<void> {
    await expect(this.page.getByRole('list', { name: 'Conversation messages' })).toContainText(text);
  }

  async sendDraft(text: string): Promise<void> {
    await this.page.getByLabel('Message').fill(text);
    await this.page.getByRole('button', { name: /Send/i }).click();
  }
}
