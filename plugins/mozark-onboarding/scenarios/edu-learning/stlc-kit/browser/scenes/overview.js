// Analyse 4a: the run, its failures and the auto-filed bugs.
module.exports = async ({ page, mark, click, hover, go, scrollBy, S }) => {
  await go('/test-runs/' + S.demoRunId);
  await page.waitForTimeout(3000);
  mark('SCENE Run summary');
  await hover(page.getByText(/^Total$/).first(), 1500);
  await hover(page.getByText(/^Failed$/).first(), 2000);
  mark('SCENE Filter failures');
  await click(page.locator('button:visible', { hasText: new RegExp((S.failedCount || '\\d+') + '\\s*Failed') }).first(), 3000);
  await scrollBy(500); await page.waitForTimeout(2500);
  await scrollBy(600); await page.waitForTimeout(2500);
  await scrollBy(-1100);
  mark('SCENE Bugs filed');
  await click(page.locator('button:visible, a:visible, [role=tab]:visible', { hasText: /^\s*Bugs/ }).first(), 3500);
  await scrollBy(500); await page.waitForTimeout(2500);
  await scrollBy(-500);
};
