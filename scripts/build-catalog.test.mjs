// Tests for scripts/lib/catalog.mjs. Run: node --test scripts/*.test.mjs (Node 24 refuses a directory)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { stripInstallSection, countWords, validateTaglines, missingImages, countErrors } from './lib/catalog.mjs';

test('stripInstallSection removes "## Install" and keeps the next section', () => {
  const md = 'Intro.\n\n## Install\n\n```text\n/plugin install x@feraudet\n```\n\n## Usage\n\nRun it.\n';
  assert.equal(stripInstallSection(md), 'Intro.\n\n## Usage\n\nRun it.\n');
});

test('stripInstallSection removes "## Installer" at the end of the file', () => {
  const md = 'Intro.\n\n## Limites\n\nAucune.\n\n## Installer\n\n```text\n/plugin install x@feraudet\n```\n';
  assert.equal(stripInstallSection(md), 'Intro.\n\n## Limites\n\nAucune.\n');
});

test('stripInstallSection keeps text when there is no install section', () => {
  const md = 'Intro.\n\n## Installation notes are not an install section\n\n## Usage\n';
  assert.equal(stripInstallSection(md), md);
});

test('countWords counts words separated by spaces', () => {
  assert.equal(countWords('  Pauses every  session before you leave. '), 6);
});

test('validateTaglines flags a missing language', () => {
  const errors = validateTaglines({ reask: { en: 'Ask the same question again.' } }, ['reask'], ['en', 'fr']);
  assert.deepEqual(errors, ['reask: no fr tagline in scripts/i18n/taglines.json']);
});

test('validateTaglines flags a missing plugin', () => {
  const errors = validateTaglines({}, ['reask'], ['en']);
  assert.deepEqual(errors, ['reask: no en tagline in scripts/i18n/taglines.json']);
});

test('validateTaglines flags 13 words and accepts 12', () => {
  const twelve = 'one two three four five six seven eight nine ten eleven twelve';
  const errors = validateTaglines({ a: { en: twelve }, b: { en: `${twelve} thirteen` } }, ['a', 'b'], ['en']);
  assert.deepEqual(errors, ['b: en tagline has 13 words (12 max)']);
});

function fakeRoot(files) {
  const root = mkdtempSync(join(tmpdir(), 'catalog-'));
  for (const f of files) {
    mkdirSync(join(root, f, '..'), { recursive: true });
    writeFileSync(join(root, f), '');
  }
  return root;
}
const complete = (n) => [`site/public/img/${n}.webp`, `site/assets/og/${n}.jpg`, `scripts/illustrations/${n}.txt`];

test('missingImages lists the plugin without webp', () => {
  const root = fakeRoot([...complete('reask'), 'site/assets/og/parallel.jpg', 'scripts/illustrations/parallel.txt']);
  assert.deepEqual(missingImages(root, ['reask', 'parallel']), [
    'parallel: missing site/public/img/parallel.webp (run scripts/illustrate.py parallel)',
  ]);
});

test('missingImages lists the plugin without its Open Graph jpg', () => {
  const root = fakeRoot(['site/public/img/reask.webp', 'scripts/illustrations/reask.txt']);
  assert.deepEqual(missingImages(root, ['reask']), [
    'reask: missing site/assets/og/reask.jpg (run scripts/illustrate.py reask)',
  ]);
});

test('missingImages lists the plugin without its scene', () => {
  const root = fakeRoot(['site/public/img/reask.webp', 'site/assets/og/reask.jpg']);
  assert.deepEqual(missingImages(root, ['reask']), ['reask: missing scripts/illustrations/reask.txt (write the scene)']);
});

test('countErrors accepts a home text with the real counts', () => {
  assert.deepEqual(countErrors('index.mdx', 'Here are 17 plugins, 21 skills.', 17, 21), []);
});

test('countErrors flags a home text with stale counts', () => {
  assert.deepEqual(countErrors('index.fr.mdx', '17 plugins, 21 skills tirés', 18, 22), [
    'index.fr.mdx: the home text must say "18 plugins" and "22 skills" (update site/content/skills/index.fr.mdx)',
  ]);
});
