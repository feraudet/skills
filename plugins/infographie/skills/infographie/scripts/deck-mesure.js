// Mesure les débordements slide par slide : bascule hidden, puis compare scroll et client.
window.mesure = () => {
  const slides = [...document.querySelectorAll('.slide')];
  const out = [];
  slides.forEach((s, i) => {
    slides.forEach((t, j) => { t.hidden = j !== i; t.classList.toggle('active', j === i); });
    const sr = s.getBoundingClientRect();
    s.querySelectorAll('.carte, pre, h2, h3, .corps, .visuel, .cartes, p').forEach(el => {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      const scrollable = ['auto', 'scroll'].includes(cs.overflowX) || ['auto', 'scroll'].includes(cs.overflowY);
      const horsSlide = r.right > sr.right + 1 || r.bottom > sr.bottom + 1 || r.left < sr.left - 1;
      const deborde = !scrollable && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1) && cs.overflow !== 'visible';
      const debordeVisible = !scrollable && el.tagName !== 'P' && (el.scrollWidth > el.clientWidth + 2);
      if (horsSlide || deborde || debordeVisible) {
        out.push(`s${i + 1} ${el.tagName}.${el.className} ${horsSlide ? 'HORS-SLIDE' : ''} sw=${el.scrollWidth} cw=${el.clientWidth} sh=${el.scrollHeight} ch=${el.clientHeight} « ${(el.textContent || '').trim().slice(0, 50)} »`);
      }
    });
  });
  slides.forEach((t, j) => { t.hidden = j !== 0; t.classList.toggle('active', j === 0); });
  return `${slides.length} slides, ${out.length} défauts\n` + out.join('\n');
};
window.montre = (n) => {
  const slides = [...document.querySelectorAll('.slide')];
  slides.forEach((t, j) => { t.hidden = j !== n - 1; t.classList.toggle('active', j === n - 1); });
  return n;
};
