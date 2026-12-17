// llms.txt and llms-full.txt of the site (https://llmstxt.org). Run: node --test scripts/*.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { buildLlmsTxt, buildLlmsFullTxt, fillCounts } from './lib/llms.mjs';

const site = {
  title: 'feraudet/skills',
  summary: 'Marketplace of {plugins} plugins and {skills} skills.',
  siteUrl: 'https://skills.example',
  repoUrl: 'https://github.com/o/r',
  marketplace: 'o',
};
const plugins = {
  reask: {
    tagline: 'Asks again.',
    description: 'Cancels your last answer and asks again.',
    version: '1.2.0',
    skills: [{ name: 'reask', dir: 'reask', description: 'Use when "/reask", "redemande".' }],
  },
  serena: {
    tagline: 'Serena tools.',
    description: 'Diagnoses Serena.',
    version: '0.3.0',
    skills: [
      { name: 'serena-doctor', dir: 'serena-doctor', description: 'Diagnoses.' },
      { name: 'serena-onboard', dir: 'serena-onboard', description: 'Onboards.' },
    ],
  },
};
const categories = [
  { label: 'Parallel sessions', plugins: ['reask'] },
  { label: 'Quality', plugins: ['serena'] },
];

test('fillCounts puts the real plugin and skill counts in the summary', () => {
  assert.equal(fillCounts(site.summary, plugins), 'Marketplace of 2 plugins and 3 skills.');
});

test('llms.txt starts with the H1 title and the summary as a blockquote', () => {
  const lines = buildLlmsTxt(site, categories, plugins).split('\n');
  assert.equal(lines[0], '# feraudet/skills');
  assert.equal(lines[1], '');
  assert.equal(lines[2], '> Marketplace of 2 plugins and 3 skills.');
});

test('llms.txt gives the install commands with the marketplace name', () => {
  const txt = buildLlmsTxt(site, categories, plugins);
  assert.match(txt, /`\/plugin marketplace add o\/r`/);
  assert.match(txt, /`\/plugin install <plugin>@o`/);
});

test('llms.txt lists each plugin under its category with its English page and tagline', () => {
  const txt = buildLlmsTxt(site, categories, plugins);
  assert.match(txt, /## Parallel sessions\n- \[reask\]\(https:\/\/skills\.example\/en\/reask\/\): Asks again\.\n/);
  assert.match(txt, /## Quality\n- \[serena\]\(https:\/\/skills\.example\/en\/serena\/\): Serena tools\.\n/);
});

test('llms.txt points to llms-full.txt', () => {
  assert.match(buildLlmsTxt(site, categories, plugins), /https:\/\/skills\.example\/llms-full\.txt/);
});

test('llms-full.txt gives each plugin its description, version, install command and skills', () => {
  const txt = buildLlmsFullTxt(site, categories, plugins);
  assert.match(txt, /### serena\n/);
  assert.match(txt, /Diagnoses Serena\./);
  assert.match(txt, /Version: 0\.3\.0/);
  assert.match(txt, /`\/plugin install serena@o`/);
  assert.match(
    txt,
    /- \[serena-onboard\]\(https:\/\/github\.com\/o\/r\/blob\/main\/plugins\/serena\/skills\/serena-onboard\/SKILL\.md\): Onboards\./,
  );
});

test('both files end with a single newline', () => {
  for (const txt of [buildLlmsTxt(site, categories, plugins), buildLlmsFullTxt(site, categories, plugins)]) {
    assert.ok(txt.endsWith('\n') && !txt.endsWith('\n\n'));
  }
});
