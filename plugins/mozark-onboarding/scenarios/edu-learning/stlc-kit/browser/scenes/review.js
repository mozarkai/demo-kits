// Analyse 4g: a verdict that correctly blames the test, then a wrong verdict and the review form.
// Uses S.review.rightTestCaseId and S.review.wrongTestCaseId. Pass --save to save the correction.
module.exports = async ({ page, mark, click, hover, go, scrollBy, S, args }) => {
  const open = async (id) => { await go(`/test-executions/${S.demoRunId}/${id}?mode=tcr&run_number=0&app_name=${encodeURIComponent(S.appName)}`); await page.waitForTimeout(5000); };
  await open(S.review.rightTestCaseId);
  mark('SCENE Test script verdict');
  await hover(page.getByText(/^Step \d+ failed/).first(), 2500);
  await hover(page.getByText(/ROOT CAUSE/i).first(), 1000);
  await hover(page.getByText(/confidence/).first(), 3000);
  await scrollBy(450, page.getByText(/RECOMMENDED NEXT STEPS/i).first()); await page.waitForTimeout(3000);
  await scrollBy(-450);
  await open(S.review.wrongTestCaseId);
  mark('SCENE Wrong verdict');
  await hover(page.getByText(/^Step \d+ failed/).first(), 2500);
  await hover(page.getByText(/confidence/).first(), 2500);
  mark('SCENE Review box');
  await click(page.locator('button:visible, [role=tab]:visible', { hasText: /^\s*Full analysis\s*$/ }).first(), 2000);
  const review = page.getByText(/Is this right\?/i).first();
  await review.scrollIntoViewIfNeeded().catch(() => {});
  await hover(review, 2500);
  const correct = page.locator('button:visible', { hasText: /Correct the category/i }).first();
  if (await correct.count()) {
    await click(correct, 3500);
    mark('SCENE Correction options');
    await page.waitForTimeout(3000);
    if (args.includes('--save') && S.review.correctCategoryLabel) {
      const opt = page.locator('button:visible, label:visible, [role=radio]:visible', { hasText: new RegExp(S.review.correctCategoryLabel, 'i') }).first();
      if (await opt.count()) await click(opt, 1500);
      const save = page.locator('button:visible', { hasText: /Save correction/i }).first();
      if (await save.count()) { await click(save, 3000); mark('SCENE Correction saved'); }
    } else {
      await page.keyboard.press('Escape'); await page.waitForTimeout(800);
      const cancel = page.locator('button:visible', { hasText: /^\s*Cancel\s*$/ }).first();
      if (await cancel.count()) await click(cancel, 1200);
    }
  }
  await page.waitForTimeout(1500);
};
