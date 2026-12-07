// Phase 2 Design: AI Author "Create test cases" from a list of requirements (max 50 per job).
// args: --job 1|2  (requirement ids come from run/state.json designJobs[job-1])
module.exports = async ({ ai, page, mark, click, type, hover, go, scrollBy, waitUntil, S, args }) => {
  const job = Number(args.includes('--job') ? args[args.indexOf('--job') + 1] : 1);
  const PICK = (S.designJobs || [])[job - 1];
  if (!PICK || !PICK.length) throw new Error('No requirements for job ' + job + ' in run/state.json (run tools/pick_requirements.py)');
  await go('/test-cases');
  mark('SCENE Test cases');
  await page.waitForTimeout(1500);
  mark('SCENE Open AI Author');
  await click(page.locator('button:visible', { hasText: /^\s*AI Author\s*$/ }).first(), 3000);
  const pickerOpen = await page.locator('button:visible:not([disabled])', { hasText: /^\s*Generate\s*$/ }).count();
  if (!pickerOpen) {
    const next = page.locator('button:visible:not([disabled])', { hasText: /Create test cases for these/ }).last();
    if (await next.count()) await click(next, 3000);
    // REHEARSAL FIX: after a finished job the AI Author offers "Create more test cases", which the original
    // patterns did not match, so every job after the first timed out on the search box.
    else if (await page.locator('button:visible:not([disabled])', { hasText: /Create more test cases/ }).count())
      await click(page.locator('button:visible:not([disabled])', { hasText: /Create more test cases/ }).last(), 3000);
    else await click(page.locator('button:visible:not([disabled])', { hasText: /^\s*Create test cases/ }).last(), 3000);
    const fromReq = page.locator('button:visible:not([disabled])', { hasText: /From requirements/ }).last();
    if (await fromReq.count()) await click(fromReq, 2500);
  }
  mark('SCENE Pick requirements');
  await page.mouse.move(1160, 400, { steps: 10 });
  for (let i = 0; i < 10; i++) { await page.mouse.wheel(0, 250); await page.waitForTimeout(80); }
  await page.waitForTimeout(800);
  await page.evaluate(async () => { for (let i = 0; i < 80; i++) { const b = document.querySelector('button[aria-label^="Remove REQ-"]'); if (!b) break; b.click(); await new Promise(r => setTimeout(r, 30)); } });
  await page.waitForTimeout(800);
  const search = page.locator('input[placeholder="Search requirements"]:visible').last();
  let n = 0; const missing = [];
  for (const id of PICK) {
    await search.scrollIntoViewIfNeeded();
    // REHEARSAL FIX: type() appends to what is already in the box, so the 2nd and 3rd typed ids became
    // "REQ-15REQ-8" and were reported MISSING_FROM_PICKER. Clear the box first.
    if (n < 3) { await search.fill(''); await type(search, id); } else await search.fill(id);
    const lab = page.locator('label:visible').filter({ has: page.locator(`span.font-mono:text-is("${id}")`) }).first();
    await lab.waitFor({ timeout: 6000 }).catch(() => {});
    if (await lab.count()) { if (n < 3) await click(lab, 800); else { await lab.click(); await page.waitForTimeout(150); } }
    else missing.push(id);
    if (n === 2) mark('SCENE Picking remaining requirements (cut)');
    n++;
  }
  if (missing.length) console.log('MISSING_FROM_PICKER', missing.join(','));
  await search.fill(''); await page.waitForTimeout(800);
  mark('SCENE Picked ' + (await page.locator('button[aria-label^="Remove REQ-"]').count()) + ' requirements');
  await hover(page.locator('button[aria-label^="Remove REQ-"]:visible').first(), 1500);
  mark('SCENE Test type and polarity');
  const neg = page.getByRole('checkbox', { name: /Negative/ }).last();
  const negBox = page.locator('label:visible, button:visible', { hasText: /^\s*Negative\s*$/ }).last();
  if (!(await neg.isChecked().catch(() => false))) await click(negBox, 1200);
  await hover(page.locator('button:visible', { hasText: /^\s*Generate\s*$/ }).last(), 1200);
  // REHEARSAL FIX: count failed cards already in the chat (from an earlier job) so they are not mistaken for this job's failure.
  const failsBefore = ((await page.evaluate(() => document.body.innerText)).match(/Something went wrong while the AI worked/gi) || []).length;
  mark('SCENE Generate');
  await click(page.locator('button:visible', { hasText: /^\s*Generate\s*$/ }).last(), 4000);
  await page.waitForTimeout(15000);
  // REHEARSAL FIX: when the project already has test cases the proposal button reads "Save N changes"
  // (new tests + existing tests to link), not "Create N test cases"; both are accepted now.
  // REHEARSAL FIX: the AI Author job can end in "Failed / Something went wrong ... Try again". The original
  // wait only looked for the success button, so it sat for the full 45 minutes. Detect the failure, click
  // Retry (up to 2 times), then stop with a clear error. (waitUntil swallows throws, so use a flag.)
  // Retry a failed job at most twice; while a failed card is still showing, wait 90 s after each Retry
  // before treating it as a new failure (the card text does not always change straight away).
  let retries = 0, gaveUp = false, lastRetry = 0;
  const ok = await waitUntil(async () => {
    if ((await page.getByRole('button', { name: /Create \d+ test cases|Save \d+ changes?/ }).count()) > 0) return true;
    const fails = ((await page.evaluate(() => document.body.innerText)).match(/Something went wrong while the AI worked/gi) || []).length;
    if (fails > failsBefore && Date.now() - lastRetry > 90e3) {
      if (retries >= 2 || /INSUFFICIENT_CREDITS/.test((ai && ai.lastError) || '')) { gaveUp = true; return true; }
      retries++; lastRetry = Date.now(); console.log('AI_JOB_FAILED: clicking Retry', retries);
      await page.locator('button:visible, a:visible, [role=button]:visible', { hasText: /^\s*Retry\s*$/ }).last().click();
      await page.waitForTimeout(10000);
    }
    return false;
  }, 'test cases generated', 45 * 60e3, 10000);
  if (gaveUp) throw new Error('AI_JOB_FAILED' + (/INSUFFICIENT_CREDITS/.test((ai && ai.lastError) || '') ? ' (INSUFFICIENT_CREDITS: the org has run out of AI credits; ask an org admin to top up)' : ': the AI Author job failed 3 times'));
  if (!ok) throw new Error('Test case generation did not finish');

  mark('SCENE Review proposed test cases');
  const createBtn = page.getByRole('button', { name: /Create \d+ test cases|Save \d+ changes?/ }).last();
  console.log('PROPOSAL', await createBtn.innerText());
  const rows = page.locator('[data-testid^="open-row-"]:visible');
  await hover(rows.nth(0), 1500);
  await click(rows.nth(0), 4500);
  await scrollBy(500, page.getByText(/steps/i).first());
  await page.waitForTimeout(2500);
  await page.keyboard.press('Escape'); await page.waitForTimeout(1200);
  await scrollBy(900, rows.nth(3));

  mark('SCENE Create test cases');
  await click(createBtn, 3000);
  if (!await waitUntil(async () => /Changes applied/i.test(await page.evaluate(() => document.body.innerText)), 'test cases created', 30 * 60e3, 5000)) throw new Error('Test cases were not created');
  await page.waitForTimeout(2500);

  mark('SCENE Test case list');
  await click(page.locator('button[aria-label="Close the AI Author"]:visible, button[title="Close the AI Author"]:visible').first(), 1500);
  await page.reload({ waitUntil: 'domcontentloaded' }); await page.waitForTimeout(5000);
  await hover(page.getByText(/Showing 1 to/).first(), 1500);
  mark('SCENE Open a test case');
  await type(page.locator('input[placeholder*="earch test case" i]:visible').first(), 'C++');
  await page.waitForTimeout(2500);
  const first = page.locator('tbody tr:visible').first();
  if (await first.count()) await click(first.locator('td').nth(3), 5000);
  await scrollBy(500);
  await page.waitForTimeout(3500);
};
