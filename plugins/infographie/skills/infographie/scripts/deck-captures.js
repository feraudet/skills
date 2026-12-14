async (page) => {
  // Capture chaque slide du deck ouvert, à 1300 px puis 400 px de large.
  const dir = '.playwright-mcp/shots';  // relatif au dossier du MCP Playwright ; à adapter
  const nom = page.url().split('/').pop().replace(/\.html.*/, '');
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  const fichiers = [];
  for (const [w, h] of [[1300, 800], [400, 860]]) {
    await page.setViewportSize({ width: w, height: h });
    await page.reload();
    await page.waitForTimeout(600);
    const n = await page.evaluate(() => document.querySelectorAll('.slide').length);
    for (let i = 0; i < n; i++) {
      await page.evaluate((k) => {
        const s = [...document.querySelectorAll('.slide')];
        s.forEach((t, j) => { t.hidden = j !== k; t.classList.toggle('active', j === k); });
        window.scrollTo(0, 0);
      }, i);
      await page.waitForTimeout(1800);
      const f = `${dir}/${nom}-${w}-${String(i + 1).padStart(2, '0')}.png`;
      await page.locator('.slide').nth(i).screenshot({ path: f });
      fichiers.push(f);
    }
  }
  await page.setViewportSize({ width: 1300, height: 800 });
  return fichiers.length + ' captures';
}
