// Analyse 4b-4f: tour one failure's Failure Intelligence page.
// args: --hero <key>  (uses S.heroes[key].testCaseId and the tour from kit.json)
module.exports = async ({ page, mark, click, hover, go, scrollBy, S, CFG, args }) => {
  const key = args[args.indexOf('--hero') + 1];
  const h = S.heroes[key]; const tour = (CFG.heroes.find(x => x.key === key).tour).split(',');
  await go(`/test-executions/${S.demoRunId}/${h.testCaseId}?mode=tcr&run_number=0&app_name=${encodeURIComponent(S.appName)}`);
  await page.waitForTimeout(5000);
  const tab = (re) => page.locator('button:visible, [role=tab]:visible, a:visible', { hasText: re }).first();
  for (const t of tour) {
    if (t === 'overview') {
      mark('SCENE Overview');
      await hover(page.getByText(/^Step \d+ failed/).first().or(page.locator('h2,h3').first()), 2500);
      await hover(page.getByText(/ROOT CAUSE/i).first(), 1200);
      await hover(page.getByText(/confidence/).first(), 2500);
      await hover(page.getByText(/FAILURE AT A GLANCE/i).first(), 2500);
      await scrollBy(450, page.getByText(/RECOMMENDED NEXT STEPS/i).first());
      await page.waitForTimeout(3000);
      await scrollBy(-450);
    }
    if (t === 'full') {
      mark('SCENE Full analysis');
      await click(tab(/^\s*Full analysis\s*$/), 2500);
      await scrollBy(500); await page.waitForTimeout(2500);
      await scrollBy(600); await page.waitForTimeout(2500);
      await scrollBy(600); await page.waitForTimeout(2500);
      await scrollBy(-1700);
      await click(tab(/^\s*Overview\s*$/), 1200);
    }
    if (t === 'logs') {
      mark('SCENE Logs & Traces');
      await click(tab(/Logs & Traces/), 3000);
      const n = tab(/^\s*Network/); if (await n.count()) await click(n, 2500);
      await scrollBy(400); await page.waitForTimeout(2500);
      const cited = page.getByText(/Cited by the analysis/i).first();
      if (await cited.count()) await hover(cited, 2500);
      const row = page.locator('tr:visible, [role=row]:visible').filter({ hasText: /500|api\// }).first();
      if (await row.count()) { await click(row, 3000); await page.waitForTimeout(1500); await page.keyboard.press('Escape'); }
      await scrollBy(-900);
    }
    if (t === 'console') {
      mark('SCENE Console');
      await click(tab(/Logs & Traces/), 2000);
      const c = tab(/^\s*Console/); if (await c.count()) { await click(c, 2500); await scrollBy(300); await page.waitForTimeout(2000); }
      await scrollBy(-300);
    }
    if (t === 'steps') {
      mark('SCENE Steps and screenshot');
      await click(tab(/^\s*Steps/), 3000);
      const failedBox = await page.locator('button:visible', { hasText: /Link Bug/ }).last().boundingBox().catch(() => null);
      const chevs = page.locator('button:visible');
      const boxes = await chevs.evaluateAll(bs => bs.map((b, i) => { const r = b.getBoundingClientRect(); return { i, x: r.x, y: r.y, w: r.width }; }));
      const c = boxes.find(b => b.x > 280 && b.x < 330 && b.w < 40 && failedBox && Math.abs(b.y - failedBox.y) < 40);
      if (c) await click(chevs.nth(c.i), 3500);
      await scrollBy(450); await page.waitForTimeout(2000);
      const imgs = page.locator('img:visible');
      const ib = await imgs.evaluateAll(im => im.map((m, i) => { const r = m.getBoundingClientRect(); return { i, x: r.x, w: r.width, h: r.height }; }));
      const big = ib.filter(b => b.x > 270 && b.w > 150 && b.h > 80).sort((a, b) => b.w * b.h - a.w * a.h)[0];
      if (big) { await click(imgs.nth(big.i), 4000); await page.keyboard.press('Escape'); await page.waitForTimeout(800); }
      await scrollBy(-450);
    }
  }
  await page.waitForTimeout(1500);
};
