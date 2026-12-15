// Pure helpers of scripts/build-catalog.mjs (tested by scripts/build-catalog.test.mjs).
import { existsSync } from 'node:fs';
import { join } from 'node:path';

const MAX_TAGLINE_WORDS = 12;

// Removes the "## Install" (English) or "## Installer" (French) section, up to the next "## " heading or the end.
// The plugin page shows the install command at the top, so the README section would repeat it.
export function stripInstallSection(md) {
  const lines = md.split('\n');
  const start = lines.findIndex((l) => /^## (Install|Installer)\s*$/.test(l));
  if (start === -1) return md;
  let end = lines.findIndex((l, i) => i > start && /^## /.test(l));
  if (end === -1) end = lines.length;
  const kept = [...lines.slice(0, start), ...lines.slice(end)];
  return kept.join('\n').replace(/\n{3,}/g, '\n\n').replace(/\n*$/, '\n');
}

export function countWords(s) {
  return s.trim().split(/\s+/).filter(Boolean).length;
}

// taglines: { "<plugin>": { "en": "...", "fr": "..." } }
export function validateTaglines(taglines, plugins, languages) {
  const errors = [];
  for (const p of plugins) {
    for (const lang of languages) {
      const t = taglines[p]?.[lang];
      if (!t) errors.push(`${p}: no ${lang} tagline in scripts/i18n/taglines.json`);
      else if (countWords(t) > MAX_TAGLINE_WORDS) errors.push(`${p}: ${lang} tagline has ${countWords(t)} words (${MAX_TAGLINE_WORDS} max)`);
    }
  }
  return errors;
}

// Each illustrated name needs its scene (to regenerate it), its site WebP and its Open Graph JPEG (read at build time).
export function missingImages(root, names) {
  const errors = [];
  for (const n of names) {
    for (const [rel, hint] of [
      [`site/public/img/${n}.webp`, `run scripts/illustrate.py ${n}`],
      [`site/assets/og/${n}.jpg`, `run scripts/illustrate.py ${n}`],
      [`scripts/illustrations/${n}.txt`, 'write the scene'],
    ]) {
      if (!existsSync(join(root, rel))) errors.push(`${n}: missing ${rel} (${hint})`);
    }
  }
  return errors;
}

// The home text (site/content/skills/index*.mdx) states the numbers of plugins and skills: they must stay true.
export function countErrors(file, text, plugins, skills) {
  if (text.includes(`${plugins} plugins`) && text.includes(`${skills} skills`)) return [];
  return [`${file}: the home text must say "${plugins} plugins" and "${skills} skills" (update site/content/skills/${file})`];
}
