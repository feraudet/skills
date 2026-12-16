// Visitor choice about audience measurement (CNIL rules). Run: node --test site/lib/*.test.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { CHOICE_TTL_MS, GA4_ID, readChoice, writeChoice } from './consent.mjs';

const T0 = Date.UTC(2026, 11, 16);

test('a stored choice reads back as is', () => {
  assert.equal(readChoice(writeChoice('accepted', T0), T0 + 1000), 'accepted');
  assert.equal(readChoice(writeChoice('refused', T0), T0 + 1000), 'refused');
});

test('with no stored choice, the banner must ask', () => {
  assert.equal(readChoice(null, T0), null);
});

test('an unreadable choice counts as absent', () => {
  for (const raw of ['', 'yes', '{}', '[1]', '{"choice":"maybe","date":1}', '{"choice":"accepted"}']) {
    assert.equal(readChoice(raw, T0), null, raw);
  }
});

test('the choice expires after 6 months, then the banner asks again', () => {
  const raw = writeChoice('accepted', T0);
  assert.equal(readChoice(raw, T0 + CHOICE_TTL_MS - 1), 'accepted');
  assert.equal(readChoice(raw, T0 + CHOICE_TTL_MS), null);
});

test('the choice is kept 6 months at most', () => {
  assert.ok(CHOICE_TTL_MS <= 183 * 24 * 3600 * 1000);
});

test('a choice dated in the future counts as absent', () => {
  assert.equal(readChoice(writeChoice('accepted', T0 + 86_400_000), T0), null);
});

test('the measurement ID is the shared feraudet.com GA4 property', () => {
  assert.equal(GA4_ID, 'G-KQ7SXZ38LF');
});
