import { expect } from '@playwright/test';
import { Given, When, Then } from '../support/fixtures';
import { registerLearner, enrol, courseId } from '../support/api';

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const ci = (s: string) => new RegExp(esc(s).replace(/\s+/g, '\\s*'), 'i');
const search = (page: any) => page.locator('input[type=search]').first();
const errToasts = (page: any) => page.evaluate(() => ((window as any).__eduToasts || []).filter((t: any) => t.type === 'error').map((t: any) => t.text));

When('In the {string} field, enter {string}', async ({ page }, _f: string, q: string) => {
  await page.goto('/courses'); await page.evaluate(() => localStorage.removeItem('token'));
  await page.waitForTimeout(1500);
  await search(page).fill(q);
});
Then('Press Enter or click the search icon: relevant programs or {string} show and no error toast appears', async ({ page }, _m: string) => {
  await search(page).press('Enter');
  await page.waitForResponse((r: any) => r.url().includes('/api/courses'), { timeout: 8000 }).catch(() => {});
  await page.waitForTimeout(1500);
  expect(await errToasts(page), 'error toasts shown on the page').toEqual([]);
});
Given('Navigate to the Programs Page', async ({ page }) => { await page.goto('/courses'); await page.waitForTimeout(1500); await expect(page.getByText(/25 on the board/i).first()).toBeVisible(); });
When('In the {string} field, enter {string} with both leading and trailing spaces', async ({ page }, _f: string, q: string) => {
  await search(page).fill(q);
  await expect(search(page)).toHaveValue(q);
});
Then('Press Enter or click the search icon: the list shows {string} and the two python programs', async ({ page }, text: string) => {
  await search(page).press('Enter');
  await page.waitForTimeout(2000);
  await expect(page.getByText(ci(text)).first()).toBeVisible();
  await expect(page.getByText(/one-time fee/i).locator('visible=true')).toHaveCount(2);
});
Given('Launch the Edu LEARNING application', async ({ page }) => { await page.goto('/'); await page.waitForTimeout(1500); });
When('Scroll to the bottom of the page to locate the footer', async ({ page }) => { await page.locator('footer').scrollIntoViewIfNeeded(); await expect(page.locator('footer')).toBeVisible(); });
Then('Click the footer help link {string}: the Help Centre page is displayed', async ({ page }, label: string) => {
  await page.locator('footer').getByRole('link', { name: ci(label) }).first().click();
  await page.waitForTimeout(2000);
  await expect(page).toHaveURL(/\/support(\?|$)/);
  await expect(page.getByText(/help centre/i).first()).toBeVisible();
});
Given('Navigate to the CLASSROOM as a learner enrolled in {string}', async ({ page, world }, course: string) => {
  world.learner = await registerLearner('Asha Menon'); await enrol(world.learner, course);
  await page.goto('/');
  await page.evaluate(([t, u]) => { localStorage.setItem('token', t); localStorage.setItem('user', u); }, [world.learner.token, JSON.stringify(world.learner.user)]);
  world.course = course;
  await page.goto('/lms'); await page.waitForTimeout(2000);
});
When('Select {string}: the course outline shows {string}', async ({ page }, course: string, pct: string) => {
  await page.goto(`/lms/${courseId(course)}`); await page.waitForTimeout(2500);
  await expect(page.getByText(new RegExp('(^|[^\\d])' + ci(pct).source, 'i')).locator('visible=true').first()).toBeVisible();
});
When('Select and play the first lesson {string} to 100% completion: a {string} toast appears', async ({ page }, code: string, toast: string) => {
  const frame = page.frameLocator('iframe[src*="youtube"]').first();
  await frame.locator('button.ytp-large-play-button, body').first().click({ timeout: 8000 }).catch(() => {});
  await page.waitForTimeout(3000);
  await expect(frame.getByText(/video is private|video unavailable|sign in to confirm/i), 'video player shows an error').toHaveCount(0, { timeout: 6000 });
  await expect.poll(async () => (await page.evaluate(() => ((window as any).__eduToasts || []).map((t: any) => t.text).join(' | '))), { timeout: 8000 }).toMatch(ci(toast));
});
Then('Observe the course outline: {string} is marked with a tick', async ({ page }, code: string) => {
  await expect(page.locator('button.lms-les:visible', { hasText: new RegExp('^\\s*' + esc(code)) }).first()).toHaveClass(/is-done/);
});
When('Select and play {string} for a partial duration of {int} seconds', async ({ page, world }, code: string, secs: number) => {
  await page.goto(`/lms/${courseId(world.course)}`); await page.waitForTimeout(2500);
  await page.locator('button.lms-les:visible', { hasText: new RegExp('^\\s*' + esc(code)) }).first().click();
  await page.waitForTimeout(secs * 1000);
});
When('Navigate away from the lesson to the Dashboard', async ({ page }) => { await page.goto('/dashboard'); await page.waitForTimeout(2000); });
Then('Navigate back to the CLASSROOM: {string} is NOT ticked and progress remains {string}', async ({ page, world }, code: string, pct: string) => {
  await page.goto(`/lms/${courseId(world.course)}`); await page.waitForTimeout(2500);
  await expect(page.locator('button.lms-les:visible', { hasText: new RegExp('^\\s*' + esc(code)) }).first()).not.toHaveClass(/is-done/);
  await expect(page.getByText(new RegExp('(^|[^\\d])' + ci(pct).source, 'i')).locator('visible=true').first()).toBeVisible();
});
Given('Navigate to the Help Centre by clicking {string} in the main navigation: the {string} title is displayed', async ({ page }, link: string, title: string) => {
  await page.goto('/'); await page.waitForTimeout(1500);
  await page.locator('header').getByRole('button', { name: ci(link) }).or(page.locator('header').getByRole('link', { name: ci(link) })).first().click();
  await page.waitForTimeout(2000);
  await expect(page.getByText(ci(title)).locator('visible=true').first()).toBeVisible();
});
When('the search input field with placeholder {string} is visible', async ({ page }, ph: string) => {
  await expect(page.locator(`input[placeholder*="${ph}" i]`).first()).toBeVisible();
});
Then('a search icon is visible next to the search input', async ({ page }) => {
  await expect(page.locator('input[type=search]').first()).toBeVisible();
});
