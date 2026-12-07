// Phase 1 Gather: PRD + screenshots into the AI Author, "Read the PRD", create the requirements.
const fs = require('fs'), path = require('path');
module.exports = async ({ ai, page, mark, click, hover, go, scrollBy, waitUntil, S, CFG, KIT }) => {
  const PRD = path.resolve(KIT, S.prdPath || CFG.prd.requirementsOnly);
  const SHOTS = fs.readdirSync(path.join(KIT, CFG.screens)).filter(f => /\.(webp|png|jpe?g)$/i.test(f)).sort().slice(0, 10).map(f => path.join(KIT, CFG.screens, f));
  const prdName = path.basename(PRD);
  await go('/requirements');
  mark('SCENE Empty requirements list');
  await hover(page.getByText('No requirements yet').first(), 1500);

  mark('SCENE Open AI Author');
  await click(page.locator('button:visible', { hasText: /^\s*AI Author\s*$/ }).first(), 2500);

  mark('SCENE Knowledge base: add PRD');
  await click(page.locator('button[aria-label="Knowledge base"]:visible, button[title="Knowledge base"]:visible').first(), 1500);
  await click(page.locator('button:visible', { hasText: /^\s*Other Docs/ }).first(), 1200);
  await page.locator('input[type=file][accept*=".pdf"]').first().setInputFiles(PRD);
  const esc = prdName.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  await waitUntil(async () => new RegExp('1 source added|' + esc, 'i').test(await page.evaluate(() => document.body.innerText)), 'PRD upload', 120e3, 2000);
  await page.waitForTimeout(2500);

  mark('SCENE Knowledge base: add screens');
  await click(page.locator('button:visible', { hasText: /Images & Screenshots/ }).first(), 1000);
  await page.locator('input[type=file][accept="image/png,image/jpeg,image/webp"]').first().setInputFiles(SHOTS);
  await waitUntil(async () => Number(((await page.evaluate(() => document.body.innerText)).match(/use (\d+) items?/) || [])[1]) >= SHOTS.length, 'screens read', 10 * 60e3, 4000);
  await page.waitForTimeout(1500);
  await click(page.locator('button[aria-label*="Close the knowledge base" i]:visible, button[title*="Close the knowledge base" i]:visible').first(), 1500);

  mark('SCENE Create and update requirements');
  await click(page.locator('button:visible', { hasText: /Create and update requirements/ }).last(), 2500);
  await click(page.locator(':visible').getByText(prdName).last(), 1200);
  // REHEARSAL FIX: count failed cards already in the chat (from an earlier job) so they are not mistaken for this job's failure.
  const failsBefore = ((await page.evaluate(() => document.body.innerText)).match(/Something went wrong while the AI worked/gi) || []).length;
  await click(page.locator('button:visible', { hasText: /Read the PRD/ }).last(), 3000);
  mark('SCENE AI reads the PRD');
  await page.waitForTimeout(12000);
  // REHEARSAL FIX: detect a failed AI Author job and press Retry (max 2) instead of waiting 25 minutes.
  // Retry a failed job at most twice; while a failed card is still showing, wait 90 s after each Retry
  // before treating it as a new failure (the card text does not always change straight away).
  let retries = 0, gaveUp = false, lastRetry = 0;
  const ok = await waitUntil(async () => {
    if ((await page.getByRole('button', { name: /Create \d+ requirements/ }).count()) > 0) return true;
    const fails = ((await page.evaluate(() => document.body.innerText)).match(/Something went wrong while the AI worked/gi) || []).length;
    if (fails > failsBefore && Date.now() - lastRetry > 90e3) {
      if (retries >= 2 || /INSUFFICIENT_CREDITS/.test((ai && ai.lastError) || '')) { gaveUp = true; return true; }
      retries++; lastRetry = Date.now(); console.log('AI_JOB_FAILED: clicking Retry', retries);
      await page.locator('button:visible, a:visible, [role=button]:visible', { hasText: /^\s*Retry\s*$/ }).last().click();
      await page.waitForTimeout(10000);
    }
    return false;
  }, 'PRD read', 25 * 60e3, 5000);
  if (gaveUp) throw new Error('AI_JOB_FAILED' + (/INSUFFICIENT_CREDITS/.test((ai && ai.lastError) || '') ? ' (INSUFFICIENT_CREDITS: the org has run out of AI credits; ask an org admin to top up)' : ': the AI Author job failed 3 times'));
  if (!ok) throw new Error('AI Author did not finish reading the PRD');

  mark('SCENE Review proposed requirements');
  const createBtn = page.getByRole('button', { name: /Create \d+ requirements/ }).last();
  console.log('PROPOSAL', await createBtn.innerText());
  const rows = page.locator('[data-testid^="open-row-"]:visible');
  await hover(rows.nth(0), 1500);
  await scrollBy(700, rows.nth(2));
  await scrollBy(700);
  await click(rows.nth(4), 4000);
  await scrollBy(400, page.getByText(/Acceptance criteria/i).first());
  await page.waitForTimeout(2500);
  await page.keyboard.press('Escape'); await page.waitForTimeout(1200);

  mark('SCENE Create requirements');
  await click(createBtn, 3000);
  if (!await waitUntil(async () => /Changes applied/i.test(await page.evaluate(() => document.body.innerText)), 'requirements created', 30 * 60e3, 5000)) throw new Error('Requirements were not created');
  await page.waitForTimeout(2500);

  mark('SCENE Requirements list');
  await click(page.locator('button[aria-label="Close the AI Author"]:visible, button[title="Close the AI Author"]:visible').first(), 1500);
  await page.reload({ waitUntil: 'domcontentloaded' }); await page.waitForTimeout(5000);
  await hover(page.getByText(/Showing 1 to/).first(), 1500);
  await scrollBy(600, page.locator('tbody tr').nth(3));
  await scrollBy(-600);
  mark('SCENE Open a requirement');
  const hero = new RegExp(CFG.heroes[0].requirement, 'i');
  const row = page.locator('tbody tr').filter({ hasText: hero }).first();
  await click((await row.count()) ? row.locator('td').nth(2) : page.locator('tbody tr').first().locator('td').nth(2), 5000);
  await scrollBy(500, page.getByText(/Acceptance criteria/i).first());
  await page.waitForTimeout(3000);
};
