import { expect, type Page } from '@playwright/test';
import { Given, When, Then } from '../support/fixtures';
import { registerLearner, enrol, completeLessons, saveToWishlist, courseId, type Learner } from '../support/api';

const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const ci = (s: string) => new RegExp(esc(s).replace(/\s+/g, '\\s*'), 'i');
const settle = async (page: Page) => { await page.waitForLoadState('load').catch(() => {}); await page.waitForTimeout(1200); };
const visibleText = (page: Page, s: string) => page.getByText(ci(s)).locator('visible=true').first();

async function signIn(page: Page, l: Learner) {
  await page.goto('/');
  await page.evaluate(([t, u]) => { localStorage.setItem('token', t); localStorage.setItem('user', u); }, [l.token, JSON.stringify(l.user)]);
}

// ---------- Context ----------
Given('I am a guest', async ({ page }) => { await page.goto('/'); await page.evaluate(() => localStorage.clear()); });
Given('the browser has no stored theme preference', async ({ page }) => { await page.goto('/'); await page.evaluate(() => localStorage.clear()); });
Given('the viewport is phone width', async ({ page }) => { await page.setViewportSize({ width: 390, height: 844 }); });

Given('I am signed in as a new learner', async ({ page, world }) => {
  world.learner = await registerLearner('Asha Menon');
  await signIn(page, world.learner);
});
Given('I am signed in as a learner enrolled in {string}', async ({ page, world }, course: string) => {
  world.learner = await registerLearner('Asha Menon');
  world.orderId = await enrol(world.learner, course);
  await signIn(page, world.learner);
});
Given('I am signed in as a learner enrolled in {string} with coupon {string}', async ({ page, world }, course: string, coupon: string) => {
  world.learner = await registerLearner('Asha Menon');
  world.orderId = await enrol(world.learner, course, coupon);
  await signIn(page, world.learner);
});
Given('the learner has completed {int} of the lessons in {string}', async ({ world }, n: number, course: string) => {
  await completeLessons(world.learner, course, n);
});
Given('the learner has saved {string} to the wishlist', async ({ world }, course: string) => {
  await saveToWishlist(world.learner, course);
});
Given('a registered learner exists', async ({ world }) => { world.learner = await registerLearner('Asha Menon'); });
Given('learner A is enrolled in {string} and learner B has no enrolments', async ({ world }, course: string) => {
  world.learnerA = await registerLearner('Arjun Rao');
  await enrol(world.learnerA, course);
  world.learnerB = await registerLearner('Bina Shah');
});

// ---------- Navigation ----------
When('I open {string}', async ({ page }, path: string) => { await page.goto(path); await settle(page); });
When('I open the program {string}', async ({ page }, name: string) => { await page.goto(`/courses/${courseId(name)}`); await settle(page); });
When('I open the classroom for {string}', async ({ page }, name: string) => { await page.goto(`/lms/${courseId(name)}`); await settle(page); });
When('I open the quiz for {string}', async ({ page }, name: string) => { await page.goto(`/lms/${courseId(name)}/quiz`); await settle(page); });
When('I open checkout for {string}', async ({ page }, name: string) => { await page.goto(`/payment/${courseId(name)}`); await settle(page); });
When('I reload the page', async ({ page }) => { await page.reload(); await settle(page); });
When('I click {string}', async ({ page }, label: string) => {
  const target = page.getByRole('button', { name: ci(label) }).or(page.getByRole('link', { name: ci(label) })).locator('visible=true').first();
  await target.click();
  await settle(page);
});
When('I click the footer link {string}', async ({ page }, label: string) => {
  const link = page.locator('footer').getByRole('link', { name: ci(label) }).first();
  await link.scrollIntoViewIfNeeded();
  await link.click();
  await settle(page);
});
When('I scroll to the footer', async ({ page }) => { await page.locator('footer').scrollIntoViewIfNeeded(); });
When('I go back to the learner home', async ({ page }) => { await page.goto('/dashboard'); await settle(page); });

// ---------- Generic assertions ----------
Then('I should see {string}', async ({ page }, text: string) => { await expect(visibleText(page, text)).toBeVisible(); });
Then('I should not see {string}', async ({ page }, text: string) => { await expect(page.getByText(ci(text)).locator('visible=true')).toHaveCount(0); });
Then('the URL path should be {string}', async ({ page }, path: string) => { await expect(page).toHaveURL(new RegExp(`${esc(path)}(\\?|$)`)); });
const toasts = (page: Page) => page.evaluate(() => (window as any).__eduToasts || []) as Promise<{ type: string; text: string }[]>;
Then('I should not see an error toast', async ({ page }) => {
  await page.waitForTimeout(1500);
  const errors = (await toasts(page)).filter((t) => t.type === 'error').map((t) => t.text);
  expect(errors, 'error toasts shown on the page').toEqual([]);
});
Then('I should see an error toast containing {string}', async ({ page }, text: string) => {
  await expect.poll(async () => (await toasts(page)).filter((t) => t.type === 'error').map((t) => t.text).join(' | '), { timeout: 8000 }).toMatch(ci(text));
});
Then('I should see a toast {string}', async ({ page }, text: string) => {
  await expect.poll(async () => (await toasts(page)).map((t) => t.text).join(' | '), { timeout: 8000 }).toMatch(ci(text));
});
Then('the {string} button should be disabled', async ({ page }, label: string) => {
  await expect(page.getByRole('button', { name: ci(label) }).locator('visible=true').last()).toBeDisabled();
});
Then('the {string} button should be enabled', async ({ page }, label: string) => {
  await expect(page.getByRole('button', { name: ci(label) }).locator('visible=true').last()).toBeEnabled();
});
Then('the page should not scroll horizontally', async ({ page }) => {
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(0);
});
Then('no toast should contain {string}', async ({ page }, text: string) => {
  await page.waitForTimeout(1500);
  const all = await page.evaluate(() => ((window as any).__eduToasts || []).map((t: any) => t.text));
  expect(all.filter((t: string) => ci(text).test(t)), 'toasts containing the text').toEqual([]);
});
