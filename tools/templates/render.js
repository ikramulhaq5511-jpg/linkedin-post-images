// node render.js <html> <outprefix> <pages> [pdf]
const { chromium } = require('playwright');
(async () => {
  const [html, out, pagesArg, pdf] = process.argv.slice(2);
  const pages = parseInt(pagesArg || '1', 10);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await page.goto('file://' + require('path').resolve(html));
  await page.evaluate(() => document.fonts.ready);
  // overflow check: any element outside its page box
  const issues = await page.evaluate(() => {
    const res = [];
    document.querySelectorAll('.page').forEach((p, i) => {
      const pr = p.getBoundingClientRect();
      p.querySelectorAll('*').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.width && (r.right > pr.right + 1 || r.bottom > pr.bottom + 1 || r.left < pr.left - 1)) res.push(`page ${i + 1}: ${el.className || el.tagName} overflows`);
      });
    });
    return res;
  });
  console.log(issues.length ? issues.slice(0, 10).join('\n') : 'no overflow');
  for (let i = 0; i < pages; i++) {
    await page.screenshot({ path: `${out}-${i + 1}.png`, clip: { x: 0, y: i * 1350, width: 1080, height: 1350 }, fullPage: true });
  }
  if (pdf) await page.pdf({ path: `${out}.pdf`, width: '1080px', height: '1350px', printBackground: true, pageRanges: `1-${pages}` });
  await browser.close();
})();
