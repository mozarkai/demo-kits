import { expect, type Page } from '@playwright/test';
import { Given, When, Then } from '../support/fixtures';

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const ci = (s: string) => new RegExp(esc(s).replace(/\s+/g, '\\s*'), 'i');
const rupees = (s: string) => Number(s.replace(/[^\d]/g, ''));

// ---------- Catalogue ----------
const searchBox = (page: Page) => page.locator('input[type=search], input[placeholder*="aluation" i]').first();
When('I search programs for {string}', async ({ page }, q: string) => {
  const r = page.waitForResponse((res) => res.url().includes('/api/courses') && res.request().method() === 'GET', { timeout: 8000 }).catch(() => null);
  await searchBox(page).fill(q);
  await searchBox(page).press('Enter');
  await r;
  await page.waitForTimeout(400);
});
When('I select the category {string}', async ({ page }, cat: string) => {
  await page.getByRole('tab', { name: new RegExp(`^\\s*${esc(cat)}\\s*\\d*\\s*$`, 'i') }).first().click();
  await page.waitForTimeout(800);
});
When('I sort programs by {string}', async ({ page }, label: string) => {
  await page.locator('select').first().selectOption({ label });
  await page.waitForTimeout(1000);
});
When('I clear the search filters', async ({ page }) => {
  await page.getByRole('button', { name: /clear filters/i }).first().click();
  await page.waitForTimeout(800);
});
const programCards = (page: Page) => page.locator('a[href^="/courses/"]:has-text("ONE-TIME FEE"), article:has-text("ONE-TIME FEE")');
Then('{int} programs should be listed', async ({ page }, n: number) => {
  await expect(page.getByText(/one-time fee/i).locator('visible=true')).toHaveCount(n);
});
Then('the result summary should read {string}', async ({ page }, text: string) => {
  await expect(page.getByText(ci(text)).first()).toBeVisible();
});
Then('the category tab {string} should show {string}', async ({ page }, tab: string, count: string) => {
  await expect(page.getByRole('tab', { name: new RegExp(`^\\s*${esc(tab)}\\s*${esc(count)}\\s*$`, 'i') }).first()).toBeVisible();
});
Then('every listed program should be in the {string} field', async ({ page }, field: string) => {
  const fields = await page.locator('main').getByText(/^(finance|technology|analytics|marketing|management)$/i).allInnerTexts();
  expect(fields.length).toBeGreaterThan(0);
  for (const f of fields) expect(f.toLowerCase()).toBe(field.toLowerCase());
});
Then('program fees should be in {word} order', async ({ page }, dir: string) => {
  const fees = (await page.getByText(/^₹[\d,]+$/).locator('visible=true').allInnerTexts()).map(rupees);
  expect(fees.length).toBeGreaterThan(5);
  const sorted = [...fees].sort((a, b) => (dir === 'ascending' ? a - b : b - a));
  expect(fees).toEqual(sorted);
});

// ---------- Program detail & syllabus ----------
When('I expand module {string}', async ({ page }, m: string) => {
  await page.getByRole('button', { name: new RegExp(`^\\s*${esc(m)}`, 'i') }).locator('visible=true').first().click();
  await page.waitForTimeout(500);
});
Then('module {string} should list {int} lessons with durations', async ({ page }, m: string, n: number) => {
  const prefix = m.replace(/^M/, '');
  await expect(page.locator('button.lms-les:visible', { hasText: new RegExp(`^\\s*${prefix}\\.`) })).toHaveCount(n);
  const texts = await page.locator('button.lms-les:visible', { hasText: new RegExp(`^\\s*${prefix}\\.`) }).allInnerTexts();
  for (const t of texts) expect(t).toMatch(/\d{1,2}:\d{2}/);
});

// ---------- Auth ----------
When('I open the create account form', async ({ page }) => {
  await page.goto('/auth');
  await page.locator('button', { hasText: /create an account/i }).first().click();
});
When('I fill the sign-up form with name {string}, email {string} and password {string}', async ({ page, world }, name: string, email: string, pw: string) => {
  const mail = email === '<unique>' ? `e2e.ui.${Date.now()}.${Math.floor(Math.random() * 1e4)}@example.com` : email === '<registered>' ? world.learner.email : email;
  await page.fill('input[name=name]', name);
  await page.fill('input[name=email]', mail);
  await page.fill('input[name=password]', pw);
});
When('I submit the sign-up form', async ({ page }) => {
  await page.locator('form button[type=submit]').click();
  await page.waitForTimeout(2500);
});
Then('the password strength should read {string}', async ({ page }, s: string) => {
  await expect(page.locator('form').getByText(new RegExp(`^\\s*${esc(s)}\\s*$`, 'i')).first()).toBeVisible();
});
When('I log in with email {string} and password {string}', async ({ page }, email: string, pw: string) => {
  await page.goto('/auth');
  await page.fill('input[name=email]', email);
  await page.fill('input[name=password]', pw);
  await page.locator('form button[type=submit]').click();
  await page.waitForTimeout(2000);
});
When('I log in as the learner', async ({ page, world }) => {
  await page.goto('/auth');
  await page.fill('input[name=email]', world.learner.email);
  await page.fill('input[name=password]', world.learner.password);
  await page.locator('form button[type=submit]').click();
  await page.waitForURL('**/dashboard');
});
When('I log in as learner {word}', async ({ page, world }, who: string) => {
  const l = world['learner' + who];
  await page.goto('/auth');
  await page.fill('input[name=email]', l.email);
  await page.fill('input[name=password]', l.password);
  await page.locator('form button[type=submit]').click();
  await page.waitForURL('**/dashboard');
  await page.waitForTimeout(1200);
});
When('I log in as the learner with a wrong password', async ({ page, world }) => {
  await page.goto('/auth');
  await page.fill('input[name=email]', world.learner.email);
  await page.fill('input[name=password]', 'Wrong-pass-123');
  await page.locator('form button[type=submit]').click();
  await page.waitForTimeout(2000);
});
When('I log out', async ({ page }) => {
  await page.getByRole('button', { name: /log out/i }).locator('visible=true').first().click();
  await page.waitForURL('**/auth');
});

// ---------- Theme ----------
When('I switch to light theme', async ({ page }) => { await page.getByRole('button', { name: /light mode/i }).first().click(); await page.waitForTimeout(400); });
Then('the theme should be {string}', async ({ page }, t: string) => {
  await expect(page.locator('html')).toHaveAttribute('data-theme', t);
});
Then('a newly opened tab should use the {string} theme', async ({ context }, t: string) => {
  const p2 = await context.newPage();
  await p2.goto('/');
  await expect(p2.locator('html')).toHaveAttribute('data-theme', t);
  await p2.close();
});

// ---------- Wishlist ----------
When('I toggle Save on the program', async ({ page }) => {
  await page.locator('button:visible', { hasText: /^\s*(save|saved)\s*$/i }).first().click();
  await page.waitForTimeout(1200);
});
Then('the Save button should read {string}', async ({ page }, s: string) => {
  await expect(page.locator('button:visible', { hasText: new RegExp(`^\\s*${esc(s)}\\s*$`, 'i') }).first()).toBeVisible();
});

// ---------- Checkout ----------
When('I choose the study pace {string}', async ({ page }, pace: string) => {
  await page.getByRole('button', { name: new RegExp(`^\\s*${esc(pace)}\\s*$`, 'i') }).first().click();
  await page.waitForTimeout(500);
});
When('I apply the coupon code {string}', async ({ page }, code: string) => {
  const reveal = page.getByRole('button', { name: /have a code/i }).first();
  if (await reveal.isVisible()) await reveal.click();
  await page.locator('input[placeholder*="EDU20" i], input[placeholder*="code" i]').first().fill(code);
  await page.getByRole('button', { name: /^\s*apply/i }).first().click();
  await page.waitForTimeout(1500);
});
When('I tap the offer {string}', async ({ page }, code: string) => {
  await page.locator('.promo-bar button', { hasText: code }).first().click();
  await page.waitForTimeout(1500);
});
Then('the total due should be {string}', async ({ page }, amount: string) => {
  const box = page.getByText(/total due/i).first().locator('xpath=ancestor::*[contains(., "₹")][1]');
  await expect(box).toContainText(amount);
});
Then('the Pay button should read {string}', async ({ page }, label: string) => {
  await expect(page.getByRole('button', { name: ci(label) }).first()).toBeVisible();
});
When('I pay for the program', async ({ page }) => {
  await expect(page.getByText(/test mode/i).first()).toBeVisible();
  await page.getByRole('button', { name: /^\s*pay/i }).first().click();
  await page.waitForURL('**/dashboard', { timeout: 20000 });
  await page.waitForTimeout(1200);
});
Then('the {string} field should be prefilled with the learner {word}', async ({ page, world }, field: string, what: string) => {
  const name = field.toLowerCase().includes('name') ? 'userName' : 'userEmail';
  await expect(page.locator(`input[name=${name}]`)).toHaveValue(what === 'name' ? world.learner.name : world.learner.email);
});
Then('I should see the signed-in email of the learner', async ({ page, world }) => {
  await expect(page.getByText(new RegExp(`signed in as\\s*${esc(world.learner.email)}`, 'i')).first()).toBeVisible();
});

// ---------- Dashboard tiles ----------
Then('the {string} tile should show {string}', async ({ page }, tile: string, value: string) => {
  const t = page.getByText(new RegExp(`^\\s*${esc(tile)}\\s*$`, 'i')).first().locator('xpath=..');
  await expect(t).toContainText(value);
});

// ---------- Classroom ----------
When('I select lesson {string} in the course outline', async ({ page }, code: string) => {
  const m = code.split('.')[0];
  const lesson = page.locator('button.lms-les:visible', { hasText: new RegExp(`^\\s*${esc(code)}`) }).first();
  if (!(await lesson.isVisible().catch(() => false))) await page.locator('button.lms-mod__head:visible', { hasText: new RegExp(`^\\s*M${m}`) }).first().click();
  await lesson.click();
  await page.waitForTimeout(1500);
});
When('I select every lesson in the course outline', async ({ page }) => {
  for (const k of [1, 2, 3]) {
    const first = page.locator('button.lms-les:visible', { hasText: new RegExp(`^\\s*0${k}\\.01`) }).first();
    if (!(await first.isVisible().catch(() => false))) await page.locator('button.lms-mod__head:visible', { hasText: new RegExp(`^\\s*M0${k}`) }).first().click();
    await page.waitForTimeout(400);
    const ls = page.locator('button.lms-les:visible', { hasText: new RegExp(`^\\s*0${k}\\.0\\d`) });
    for (let i = 0; i < (await ls.count()); i++) { await ls.nth(i).click(); await page.waitForTimeout(900); }
  }
});
When('I play the lesson video', async ({ page }) => {
  const frame = page.frameLocator('iframe[src*="youtube"]').first();
  await frame.locator('button.ytp-large-play-button, .ytp-cued-thumbnail-overlay, body').first().click({ timeout: 8000 }).catch(() => {});
  await page.waitForTimeout(3000);
});
Then('the lesson video should be playable', async ({ page }) => {
  const frame = page.frameLocator('iframe[src*="youtube"]').first();
  await expect(frame.getByText(/video is private|video unavailable|sign in to confirm/i)).toHaveCount(0, { timeout: 8000 });
  await expect(frame.locator('video')).toHaveCount(1, { timeout: 8000 });
});
Then('the course outline should show {string}', async ({ page }, s: string) => {
  await expect(page.getByText(new RegExp('(^|[^\\d])' + ci(s).source, 'i')).locator('visible=true').first()).toBeVisible();
});
Then('lesson {string} should not be marked done', async ({ page }, code: string) => {
  await expect(page.locator('button.lms-les:visible', { hasText: new RegExp(`^\\s*${esc(code)}`) }).first()).not.toHaveClass(/is-done/);
});
Then('lesson {string} should be marked done', async ({ page }, code: string) => {
  const m = code.split('.')[0];
  const lesson = page.locator('button.lms-les:visible', { hasText: new RegExp(`^\\s*${esc(code)}`) }).first();
  if (!(await lesson.isVisible().catch(() => false))) await page.locator('button.lms-mod__head:visible', { hasText: new RegExp(`^\\s*M${m}`) }).first().click();
  await expect(lesson).toHaveClass(/is-done/);
});

// ---------- Quiz ----------
const ANSWERS_4_OF_5 = [['POST'], ['React', 'Vue'], ['Fetches remote changes'], ['Stack'], ['O(1) on average']];
When('I answer the quiz with 4 of 5 correct and submit', async ({ page }) => {
  await page.getByRole('button', { name: /start quiz|retake quiz/i }).first().click();
  for (const picks of ANSWERS_4_OF_5) {
    for (const p of picks) await page.locator('label:visible', { hasText: p }).first().click();
    await page.getByRole('button', { name: /next|review answers/i }).locator('visible=true').last().click();
    await page.waitForTimeout(400);
  }
  await page.getByRole('button', { name: /submit answers/i }).click();
  await page.waitForTimeout(2500);
});
Then('every question in the results should show an explanation', async ({ page }) => {
  await expect(page.getByText(/^\s*why\s*$/i)).toHaveCount(5);
});

// ---------- Mentors ----------
When('I filter mentors by {string}', async ({ page }, f: string) => {
  await page.getByRole('tab', { name: new RegExp(`^\\s*${esc(f)}\\s*$`, 'i') }).first().click();
  await page.waitForTimeout(1000);
});
When('I search mentors for {string}', async ({ page }, q: string) => {
  await page.locator('input[type=search]').first().fill(q);
  await page.locator('input[type=search]').first().press('Enter');
  await page.waitForTimeout(1200);
});
Then('{int} mentor cards should be listed', async ({ page }, n: number) => {
  await expect(page.locator('a[href^="/mentors/"]:visible')).toHaveCount(n);
});
Then('the mentor list should include {string}', async ({ page }, name: string) => {
  await expect(page.locator('a[href^="/mentors/"]:visible', { hasText: name }).first()).toBeVisible();
});
Then('every mentor card should show rating, experience, languages, price and next slot', async ({ page }) => {
  const cards = page.locator('article:visible, li:visible').filter({ has: page.locator('a[href^="/mentors/"]') });
  const texts = (await cards.allInnerTexts()).filter((t) => /book a session/i.test(t));
  expect(texts.length).toBeGreaterThan(0);
  for (const t of texts) {
    expect(t).toMatch(/★?\s*\d\.\d/);
    expect(t).toMatch(/\d+\s*yrs/i);
    expect(t).toMatch(/speaks/i);
    expect(t).toMatch(/₹[\d,]+\s*\/\s*30 min|free intro/i);
    expect(t).toMatch(/next:/i);
  }
});
Then('the booking calendar should show {int} days with open-slot counts', async ({ page }, n: number) => {
  const days = page.locator('button:visible', { hasText: /^\s*(mon|tue|wed|thu|fri|sat|sun)\s*\d{1,2}\s*[a-z]{3}/i });
  await expect(days).toHaveCount(n);
  expect(await page.locator('button:visible', { hasText: /\d+\s*open/i }).count()).toBeGreaterThan(0);
});
When('I pick the first booking date with open slots', async ({ page }) => {
  await page.locator('button:visible', { hasText: /\d+\s*open/i }).first().click();
  await page.waitForTimeout(800);
});
When('I pick the first open time slot', async ({ page }) => {
  await page.locator('button:visible:not([disabled])', { hasText: /^\s*\d{1,2}:\d{2}\s*[AP]M\s*$/ }).first().click();
});
Then('taken time slots should not be selectable', async ({ page }) => {
  const taken = page.locator('button:visible', { hasText: /taken/i });
  expect(await taken.count()).toBeGreaterThan(0);
  await expect(taken.first()).toBeDisabled();
});

// ---------- Support ----------
When('I fill the contact form with name {string}, email {string}, topic {string}, subject {string} and message {string}', async ({ page }, name: string, email: string, topic: string, subject: string, message: string) => {
  const name_ = page.locator('#sup-name'); if (await name_.isEditable()) await name_.fill(name);
  const mail = page.locator('#sup-email'); if (await mail.isEditable()) await mail.fill(email);
  if (topic) await page.locator('#sup-topic').selectOption({ label: topic });
  await page.locator('#sup-subject').fill(subject);
  await page.locator('#sup-msg').fill(message);
});
When('I send the contact form', async ({ page }) => {
  await page.getByRole('button', { name: /send message/i }).click();
  await page.waitForTimeout(800);
});
When('I search the help articles for {string}', async ({ page }, q: string) => {
  await page.locator('input[type=search]').first().fill(q);
  await page.waitForTimeout(800);
});
Then('{int} FAQ answer(s) should be listed', async ({ page }, n: number) => {
  await expect(page.getByText(new RegExp(`^\\s*${n}\\s*answers?\\s*$`, 'i')).first()).toBeVisible();
});

// ---------- Profile ----------
When('I fill the change password form with current {string}, new {string} and confirm {string}', async ({ page, world }, cur: string, nw: string, conf: string) => {
  const pw = page.locator('input[type=password]');
  await pw.nth(0).fill(cur === '<current>' ? world.learner.password : cur);
  await pw.nth(1).fill(nw);
  await pw.nth(2).fill(conf);
  await page.getByRole('button', { name: /update password/i }).click();
  await page.waitForTimeout(800);
});

Then('the header should not show {string}', async ({ page }, text: string) => {
  await expect(page.locator('header').getByText(ci(text)).locator('visible=true')).toHaveCount(0);
});
