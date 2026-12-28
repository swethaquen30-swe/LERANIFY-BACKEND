import { test, expect } from '../config/fixtures';

const FUTURE_DATE = (() => {
  const d = new Date();
  d.setDate(d.getDate() + 10);
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
})();

const FUTURE_DATETIME_LOCAL = `${FUTURE_DATE}T10:30`;

test.describe('Admin Announcements, Events, Fees & Profile Extended (WEB-092..WEB-148)', () => {
  test.beforeEach(async ({ seedSession, blockUnsafeWrites }) => {
    await seedSession(9001, 'Admin');
    await blockUnsafeWrites();
  });

  // ── Admin Announcements (16) ────────────────────────────────────────────────
  test('WEB-092: Empty announcements list renders empty state', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/admin/announcements');
    await expect(page.getByText(/no announcements/i)).toBeVisible();
  });

  test('WEB-093: Invalid announcements payload shows error message', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: 'bad-shape' });
    await page.goto('/admin/announcements');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-094: Announcements HTTP 500 shows error and retry option', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: false, message: 'Server error' }, 500);
    await page.goto('/admin/announcements');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-095: Empty announcement title blocks submission', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    let posted = false;
    await page.route('**/api/add_announcement.php**', async (route) => {
      posted = true;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true }) });
    });
    await page.goto('/admin/announcements');
    await page.getByLabel('Message').fill('Body without title');
    await page.getByRole('button', { name: 'Send announcement' }).click();
    const missing = await page.locator('form input').first().evaluate((el) => (el as HTMLInputElement).validity.valueMissing);
    expect(missing).toBe(true);
    expect(posted).toBe(false);
  });

  test('WEB-096: Empty announcement message blocks submission', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    let posted = false;
    await page.route('**/api/add_announcement.php**', async (route) => {
      posted = true;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true }) });
    });
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Title only');
    await page.getByRole('button', { name: 'Send announcement' }).click();
    const missing = await page.getByLabel('Message').evaluate((el) => (el as HTMLTextAreaElement).validity.valueMissing);
    expect(missing).toBe(true);
    expect(posted).toBe(false);
  });

  test('WEB-097: Creating immediate announcement sends is_scheduled=0', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    let capturedBody = '';
    await page.route('**/api/add_announcement.php**', async (route) => {
      capturedBody = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Announcement sent.' }) });
    });
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Immediate Notice');
    await page.getByLabel('Message').fill('Assembly at 9 AM.');
    await page.getByRole('button', { name: 'Send announcement' }).click();
    await expect(page.getByRole('status')).toContainText('Announcement sent.');
    expect(capturedBody).toContain('is_scheduled');
    expect(capturedBody).toMatch(/"is_scheduled":0|is_scheduled=0/);
  });

  test('WEB-098: Creating announcement targeted to Student', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    let capturedBody = '';
    await page.route('**/api/add_announcement.php**', async (route) => {
      capturedBody = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Saved.' }) });
    });
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Student Update');
    await page.getByLabel('Message').fill('Bring lab coats.');
    await page.getByLabel('Send to').selectOption('Student');
    await page.getByRole('button', { name: 'Send announcement' }).click();
    await expect(page.getByRole('status')).toContainText('Saved.');
    expect(capturedBody).toMatch(/Student/);
  });

  test('WEB-099: Creating announcement targeted to Staff', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    let capturedBody = '';
    await page.route('**/api/add_announcement.php**', async (route) => {
      capturedBody = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Saved.' }) });
    });
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Staff Briefing');
    await page.getByLabel('Message').fill('Meeting at 3 PM.');
    await page.getByLabel('Send to').selectOption('Staff');
    await page.getByRole('button', { name: 'Send announcement' }).click();
    await expect(page.getByRole('status')).toContainText('Saved.');
    expect(capturedBody).toMatch(/Staff/);
  });

  test('WEB-100: Enabling schedule toggle shows date/time input', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.goto('/admin/announcements');
    await expect(page.getByLabel('Scheduled date and time')).toHaveCount(0);
    await page.getByLabel('Schedule for later').check();
    await expect(page.getByLabel('Scheduled date and time')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Save scheduled announcement' })).toBeVisible();
  });

  test('WEB-101: Scheduled submission requires valid scheduled_at value', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    let posted = false;
    await page.route('**/api/add_announcement.php**', async (route) => {
      posted = true;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true }) });
    });
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Future Notice');
    await page.getByLabel('Message').fill('Check schedule.');
    await page.getByLabel('Schedule for later').check();
    await page.getByRole('button', { name: 'Save scheduled announcement' }).click();
    const missing = await page.getByLabel('Scheduled date and time').evaluate((el) => (el as HTMLInputElement).validity.valueMissing);
    expect(missing).toBe(true);
    expect(posted).toBe(false);
  });

  test('WEB-102: Scheduled announcement sends is_scheduled=1 and formatted timestamp', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    let capturedBody = '';
    await page.route('**/api/add_announcement.php**', async (route) => {
      capturedBody = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'OK' }) });
    });
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Scheduled Notice');
    await page.getByLabel('Message').fill('Sent later.');
    await page.getByLabel('Schedule for later').check();
    await page.getByLabel('Scheduled date and time').fill(FUTURE_DATETIME_LOCAL);
    await page.getByRole('button', { name: 'Save scheduled announcement' }).click();
    await expect(page.getByRole('status')).toContainText('Scheduled announcement saved.');
    expect(capturedBody).toMatch(/"is_scheduled":1|is_scheduled=1/);
    expect(capturedBody).toContain(`${FUTURE_DATE} 10:30:00`);
  });

  test('WEB-103: Server success=false displays error and keeps draft', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('add_announcement.php', { success: false, message: 'Announcement rejected' }, 200);
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Draft Title');
    await page.getByLabel('Message').fill('Draft Body');
    await page.getByRole('button', { name: 'Send announcement' }).click();
    await expect(page.getByRole('alert')).toContainText('Announcement rejected');
    await expect(page.getByLabel('Title')).toHaveValue('Draft Title');
    await expect(page.getByLabel('Message')).toHaveValue('Draft Body');
  });

  test('WEB-104: HTTP 500 during announcement submit re-enables button', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await mockJson('add_announcement.php', { success: false, message: 'Internal failure' }, 500);
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Retry Title');
    await page.getByLabel('Message').fill('Retry Body');
    await page.getByRole('button', { name: 'Send announcement' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Send announcement' })).toBeEnabled();
  });

  test('WEB-105: Submit button disables during in-flight announcement request', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', { success: true, announcements: [] });
    await page.route('**/api/add_announcement.php**', async (route) => {
      await new Promise((r) => setTimeout(r, 350));
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Saved.' }) });
    });
    await page.goto('/admin/announcements');
    await page.getByLabel('Title').fill('Slow Notice');
    await page.getByLabel('Message').fill('In-flight check.');
    await page.getByRole('button', { name: 'Send announcement' }).click();
    await expect(page.getByRole('button', { name: /Saving/i })).toBeDisabled();
    await expect(page.getByRole('status')).toContainText('Saved.');
  });

  test('WEB-106: Long multi-line announcement text wraps cleanly', async ({ page, mockJson }) => {
    const longMsg = 'Line1 '.repeat(35) + '\nSecond line of announcement.';
    await mockJson('get_announcements.php', {
      success: true,
      announcements: [{ id: 5, title: 'Long Wrap', message: longMsg, send_to: 'Both', is_scheduled: 0, created_at: '2026-01-15 09:00:00' }],
    });
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto('/admin/announcements');
    await expect(page.getByText('Long Wrap')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });

  test('WEB-107: Scheduled badge displays on rows with is_scheduled=1', async ({ page, mockJson }) => {
    await mockJson('get_announcements.php', {
      success: true,
      announcements: [
        { id: 8, title: 'Planned Drill', message: 'Scheduled message.', send_to: 'Both', is_scheduled: 1, scheduled_at: `${FUTURE_DATE} 10:00:00` },
      ],
    });
    await page.goto('/admin/announcements');
    await expect(page.getByText('Scheduled', { exact: true })).toBeVisible();
    await expect(page.getByText(`Scheduled for ${FUTURE_DATE} 10:00:00`)).toBeVisible();
  });

  // ── Admin Events & Holidays (15) ────────────────────────────────────────────
  test('WEB-110: Event and Holiday rows render distinct visual badges', async ({ page, mockJson }) => {
    await mockJson('get_events.php', {
      success: true,
      events: [
        { id: 1, title: 'Annual Day', description: 'Main hall', event_date: FUTURE_DATE, type: 'Event' },
        { id: 2, title: 'Spring Break', description: 'Closed', event_date: FUTURE_DATE, type: 'Holiday' },
      ],
    });
    await page.goto('/admin/events');
    const eventBadge = page.locator('article', { hasText: 'Annual Day' }).getByText('Event', { exact: true });
    const holidayBadge = page.locator('article', { hasText: 'Spring Break' }).getByText('Holiday', { exact: true });
    await expect(eventBadge).toBeVisible();
    await expect(holidayBadge).toBeVisible();
    expect(await eventBadge.getAttribute('class')).not.toBe(await holidayBadge.getAttribute('class'));
  });

  test('WEB-111: Empty events list shows clean empty state', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/events');
    await expect(page.getByText('No upcoming events')).toBeVisible();
  });

  test('WEB-112: Invalid events payload shows validation error', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: 'invalid' });
    await page.goto('/admin/events');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-113: get_events HTTP 500 surfaces alert with Retry', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: false, message: 'DB failure' }, 500);
    await page.goto('/admin/events');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-114: Add event blocked when title empty', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Date').fill(FUTURE_DATE);
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    const missing = await page.locator('form input').first().evaluate((el) => (el as HTMLInputElement).validity.valueMissing);
    expect(missing).toBe(true);
  });

  test('WEB-115: Add event blocked when event_date empty', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Title').fill('No Date Event');
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    const missing = await page.getByLabel('Date').evaluate((el) => (el as HTMLInputElement).validity.valueMissing);
    expect(missing).toBe(true);
  });

  test('WEB-116: Creating Event sends type=Event and refreshes list', async ({ page, mockJson }) => {
    let calls = 0;
    await page.route('**/api/get_events.php**', async (route) => {
      calls += 1;
      const events = calls > 1
        ? [{ id: 10, title: 'Quiz Fest', description: 'Room 1', event_date: FUTURE_DATE, type: 'Event' }]
        : [];
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, events }) });
    });
    let payload = '';
    await page.route('**/api/add_event.php**', async (route) => {
      payload = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Event added.' }) });
    });
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Title').fill('Quiz Fest');
    await page.getByLabel('Type').selectOption('Event');
    await page.getByLabel('Date').fill(FUTURE_DATE);
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    await expect(page.getByText('Quiz Fest')).toBeVisible();
    expect(payload).toContain('Event');
    expect(calls).toBeGreaterThanOrEqual(2);
  });

  test('WEB-117: Creating Holiday sends type=Holiday and refreshes list', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    let payload = '';
    await page.route('**/api/add_event.php**', async (route) => {
      payload = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Holiday added.' }) });
    });
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Title').fill('Winter Holiday');
    await page.getByLabel('Type').selectOption('Holiday');
    await page.getByLabel('Date').fill(FUTURE_DATE);
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    await expect(page.getByRole('status')).toContainText('Holiday added.');
    expect(payload).toContain('Holiday');
  });

  test('WEB-118: Optional event description blank succeeds', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    await mockJson('add_event.php', { success: true, message: 'Added without desc.' });
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Title').fill('Quick Holiday');
    await page.getByLabel('Date').fill(FUTURE_DATE);
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    await expect(page.getByRole('status')).toContainText('Added without desc.');
  });

  test('WEB-119: created_by uses signed-in Admin session userId (not hardcoded 1)', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    let payload = '';
    await page.route('**/api/add_event.php**', async (route) => {
      payload = route.request().postData() || '';
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Added.' }) });
    });
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Title').fill('Session Check Event');
    await page.getByLabel('Date').fill(FUTURE_DATE);
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    await expect(page.getByRole('status')).toContainText('Added.');
    expect(payload).toContain('9001');
  });

  test('WEB-120: Event server success=false keeps form open with message', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    await mockJson('add_event.php', { success: false, message: 'Duplicate event' }, 200);
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Title').fill('Dup Event');
    await page.getByLabel('Date').fill(FUTURE_DATE);
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    await expect(page.getByRole('alert')).toContainText('Duplicate event');
    await expect(page.getByLabel('Title')).toHaveValue('Dup Event');
  });

  test('WEB-121: Event network error re-enables submit button', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    await mockJson('add_event.php', { success: false, message: 'Timeout' }, 500);
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Title').fill('Net Fail Event');
    await page.getByLabel('Date').fill(FUTURE_DATE);
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Add to schedule' })).toBeEnabled();
  });

  test('WEB-122: Duplicate click blocked while submitting event', async ({ page, mockJson }) => {
    await mockJson('get_events.php', { success: true, events: [] });
    await page.route('**/api/add_event.php**', async (route) => {
      await new Promise((r) => setTimeout(r, 350));
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Saved event.' }) });
    });
    await page.goto('/admin/events');
    await page.getByRole('button', { name: 'Add event' }).click();
    await page.getByLabel('Title').fill('Lock Check');
    await page.getByLabel('Date').fill(FUTURE_DATE);
    await page.getByRole('button', { name: 'Add to schedule' }).click();
    await expect(page.getByRole('button', { name: /Saving/i })).toBeDisabled();
    await expect(page.getByRole('status')).toContainText('Saved event.');
  });

  test('WEB-123: Calendar date filter narrows events list accurately', async ({ page, mockJson }) => {
    const today = new Date();
    const y = today.getFullYear();
    const m = String(today.getMonth() + 1).padStart(2, '0');
    const day1 = `${y}-${m}-15`;
    const day2 = `${y}-${m}-20`;
    await mockJson('get_events.php', {
      success: true,
      events: [
        { id: 1, title: 'Event Fifteen', description: '', event_date: day1, type: 'Event' },
        { id: 2, title: 'Event Twenty', description: '', event_date: day2, type: 'Holiday' },
      ],
    });
    await page.goto('/admin/events');
    await expect(page.getByText('Event Fifteen')).toBeVisible();
    await expect(page.getByText('Event Twenty')).toBeVisible();
    await page.getByRole('gridcell', { name: /15,.*1 scheduled/i }).click();
    await expect(page.getByText('Event Fifteen')).toBeVisible();
    await expect(page.getByText('Event Twenty')).toHaveCount(0);
    await page.getByRole('button', { name: 'View all' }).click();
    await expect(page.getByText('Event Twenty')).toBeVisible();
  });

  test('WEB-124: HTML tags inside event title/description render escaped', async ({ page, mockJson }) => {
    let alerted = false;
    page.on('dialog', async (d) => { alerted = true; await d.dismiss(); });
    await mockJson('get_events.php', {
      success: true,
      events: [{ id: 1, title: '<img src=x onerror=alert(1)>', description: '<b>bold</b>', event_date: FUTURE_DATE, type: 'Event' }],
    });
    await page.goto('/admin/events');
    await expect(page.getByText('<img src=x onerror=alert(1)>')).toBeVisible();
    await expect(page.getByText('<b>bold</b>')).toBeVisible();
    expect(alerted).toBe(false);
  });

  // ── Admin Fees (15) ─────────────────────────────────────────────────────────
  test('WEB-126: Fee status filter requests Paid records', async ({ page }) => {
    const requestedUrls: string[] = [];
    await page.route('**/api/get_fees.php**', async (route) => {
      requestedUrls.push(route.request().url());
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, fees: [{ id: 1, student_name: 'Paid Student', total_amount: 1000, pending_amount: 0, status: 'Paid' }] }) });
    });
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Paid', exact: true }).click();
    await expect(page.getByText('Paid Student')).toBeVisible();
    expect(requestedUrls.some((u) => u.includes('status=Paid'))).toBe(true);
  });

  test('WEB-127: Fee status filter requests Pending records', async ({ page }) => {
    const requestedUrls: string[] = [];
    await page.route('**/api/get_fees.php**', async (route) => {
      requestedUrls.push(route.request().url());
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, fees: [{ id: 2, student_name: 'Due Student', total_amount: 1000, pending_amount: 500, status: 'Pending' }] }) });
    });
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Pending', exact: true }).click();
    await expect(page.getByText('Due Student')).toBeVisible();
    expect(requestedUrls.some((u) => u.includes('status=Pending'))).toBe(true);
  });

  test('WEB-128: Empty fees list renders empty state', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: [] });
    await page.goto('/admin/fees');
    await expect(page.getByText(/no fee/i)).toBeVisible();
  });

  test('WEB-129: Invalid fees payload handled gracefully', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: 'not-an-array' });
    await page.goto('/admin/fees');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-130: Fees HTTP 500 displays error with Retry', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: false, message: 'Server down' }, 500);
    await page.goto('/admin/fees');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-131: Add fee blocked when student name missing', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: [] });
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Add fee record' }).click();
    await page.getByLabel('Total fee (₹)').fill('5000');
    await page.getByLabel('Pending amount (₹)').fill('1000');
    await page.locator('form').getByRole('button', { name: 'Add fee record' }).click();
    const missing = await page.locator('form').getByLabel('Student name').evaluate((el) => (el as HTMLInputElement).validity.valueMissing);
    expect(missing).toBe(true);
  });

  test('WEB-132: Add fee rejects non-numeric total/pending values', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: [] });
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Add fee record' }).click();
    const totalType = await page.getByLabel('Total fee (₹)').getAttribute('type');
    const pendingType = await page.getByLabel('Pending amount (₹)').getAttribute('type');
    expect(totalType).toBe('number');
    expect(pendingType).toBe('number');
  });

  test('WEB-133: Add fee rejects negative amounts', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: [] });
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Add fee record' }).click();
    await page.locator('form').getByLabel('Student name').fill('Neg Student');
    await page.getByLabel('Total fee (₹)').fill('1000');
    await page.getByLabel('Pending amount (₹)').fill('-50');
    await page.locator('form').getByRole('button', { name: 'Add fee record' }).click();
    const rangeUnderflow = await page.getByLabel('Pending amount (₹)').evaluate((el) => (el as HTMLInputElement).validity.rangeUnderflow);
    expect(rangeUnderflow).toBe(true);
  });

  test('WEB-134: pending > total validation shows error', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: [] });
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Add fee record' }).click();
    await page.locator('form').getByLabel('Student name').fill('Over Student');
    await page.getByLabel('Total fee (₹)').fill('1000');
    await page.getByLabel('Pending amount (₹)').fill('1500');
    await page.locator('form').getByRole('button', { name: 'Add fee record' }).click();
    await expect(page.getByRole('alert')).toContainText(/between zero and the total fee/i);
  });

  test('WEB-135: Valid fee submission posts to add_fee.php and refreshes', async ({ page }) => {
    let calls = 0;
    await page.route('**/api/get_fees.php**', async (route) => {
      calls += 1;
      const fees = calls > 1
        ? [{ id: 9, student_name: 'New Fee Student', total_amount: 12000, pending_amount: 2000, status: 'Pending' }]
        : [];
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, fees }) });
    });
    let posted = false;
    await page.route('**/api/add_fee.php**', async (route) => {
      posted = true;
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify({ success: true, message: 'Fee saved.' }) });
    });
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Add fee record' }).click();
    await page.locator('form').getByLabel('Student name').fill('New Fee Student');
    await page.getByLabel('Total fee (₹)').fill('12000');
    await page.getByLabel('Pending amount (₹)').fill('2000');
    await page.locator('form').getByRole('button', { name: 'Add fee record' }).click();
    await expect(page.getByText('New Fee Student')).toBeVisible();
    expect(posted).toBe(true);
    expect(calls).toBeGreaterThanOrEqual(2);
  });

  test('WEB-136: Adding Paid fee (pending=0) displays Paid status', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: [] });
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Add fee record' }).click();
    await page.locator('form').getByLabel('Student name').fill('Paid Fee Preview');
    await page.getByLabel('Total fee (₹)').fill('5000');
    await page.getByLabel('Pending amount (₹)').fill('0');
    await expect(page.locator('form')).toContainText('Paid');
  });

  test('WEB-137: Fee server failure preserves form inputs and shows error', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: [] });
    await mockJson('add_fee.php', { success: false, message: 'Could not persist' }, 200);
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Add fee record' }).click();
    await page.locator('form').getByLabel('Student name').fill('Keep Me');
    await page.getByLabel('Total fee (₹)').fill('5000');
    await page.getByLabel('Pending amount (₹)').fill('1000');
    await page.locator('form').getByRole('button', { name: 'Add fee record' }).click();
    await expect(page.getByRole('alert')).toContainText('Could not persist');
    await expect(page.locator('form').getByLabel('Student name')).toHaveValue('Keep Me');
  });

  test('WEB-138: HTTP 500 on add_fee re-enables submit button', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', { success: true, fees: [] });
    await mockJson('add_fee.php', { success: false, message: 'Boom' }, 500);
    await page.goto('/admin/fees');
    await page.getByRole('button', { name: 'Add fee record' }).click();
    await page.locator('form').getByLabel('Student name').fill('Retry Fee');
    await page.getByLabel('Total fee (₹)').fill('5000');
    await page.getByLabel('Pending amount (₹)').fill('1000');
    await page.locator('form').getByRole('button', { name: 'Add fee record' }).click();
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.locator('form').getByRole('button', { name: 'Add fee record' })).toBeEnabled();
  });

  test('WEB-139: No Edit/Pay/Delete buttons are exposed on fees page', async ({ page, mockJson }) => {
    await mockJson('get_fees.php', {
      success: true,
      fees: [{ id: 1, student_name: 'Readonly Row', total_amount: 5000, pending_amount: 500, status: 'Pending' }],
    });
    await page.goto('/admin/fees');
    await expect(page.getByText('Readonly Row')).toBeVisible();
    await expect(page.getByRole('button', { name: /edit|pay|delete/i })).toHaveCount(0);
  });

  test('WEB-140: Fee table displays cleanly on mobile width (390px)', async ({ page, mockJson }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await mockJson('get_fees.php', {
      success: true,
      fees: [{ id: 1, student_name: 'Mobile Student', total_amount: 15000, pending_amount: 3000, status: 'Pending' }],
    });
    await page.goto('/admin/fees');
    await expect(page.getByText('Mobile Student')).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBe(false);
  });

  // ── Admin Profile (7) ───────────────────────────────────────────────────────
  test('WEB-141: AdminProfilePage loads signed-in admin via get_user_profile.php', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9001, role: 'Admin', full_name: 'QA Principal', email: 'principal@example.test', phone: '9999900001' },
    });
    await page.goto('/admin/profile');
    await expect(page.getByText('QA Principal')).toBeVisible();
    await expect(page.getByText('principal@example.test')).toBeVisible();
  });

  test('WEB-143: Missing admin profile response displays error cleanly', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: true });
    await page.goto('/admin/profile');
    await expect(page.getByRole('alert')).toBeVisible();
  });

  test('WEB-144: Admin profile HTTP 500 displays alert and Retry', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: false, message: 'Server error' }, 500);
    await page.goto('/admin/profile');
    await expect(page.getByRole('alert')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Retry' })).toBeVisible();
  });

  test('WEB-145: Password field is never rendered in AdminProfilePage', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9001, role: 'Admin', full_name: 'QA Principal', email: 'principal@example.test', password: 'LEAKED_SHOULD_NOT_SHOW' },
    });
    await page.goto('/admin/profile');
    await expect(page.getByText('QA Principal')).toBeVisible();
    await expect(page.getByText('LEAKED_SHOULD_NOT_SHOW')).toHaveCount(0);
    await expect(page.locator('input[type="password"]')).toHaveCount(0);
  });

  test('WEB-146: AdminProfilePage is strictly read-only (no edit/save buttons)', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9001, role: 'Admin', full_name: 'QA Principal', email: 'principal@example.test' },
    });
    await page.goto('/admin/profile');
    await expect(page.getByText('QA Principal')).toBeVisible();
    await expect(page.getByRole('button', { name: /edit|save|update/i })).toHaveCount(0);
  });

  test('WEB-147: Stale session (User not found) displays error alert on AdminProfilePage', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', { success: false, message: 'User not found' }, 200);
    await page.goto('/admin/profile');
    await expect(page.getByRole('alert')).toContainText(/user not found/i);
  });

  test('WEB-148: Sign-out from Admin workspace clears session and redirects', async ({ page, mockJson }) => {
    await mockJson('get_user_profile.php', {
      success: true,
      user: { id: 9001, role: 'Admin', full_name: 'QA Principal', email: 'principal@example.test' },
    });
    await page.goto('/admin/profile');
    await page.getByRole('button', { name: /sign out|log out/i }).click();
    await expect(page).toHaveURL(/\/login$/);
    const stored = await page.evaluate(() => window.localStorage.getItem('learnify_session'));
    expect(stored).toBeNull();
  });
});
