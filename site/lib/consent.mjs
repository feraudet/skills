// Consent to audience measurement (Google Analytics 4), following the CNIL rules:
// nothing loads before an explicit "Accept", refusing is as easy as accepting,
// and the choice is kept 6 months at most before the banner asks again.
// The choice lives in the visitor's localStorage.

/** Measurement ID of the GA4 property shared by the feraudet.com sites. */
export const GA4_ID = 'G-KQ7SXZ38LF';

/** localStorage key of the choice. */
export const CHOICE_KEY = 'feraudet-skills-consent';

/** How long the choice is kept: 6 months (182 days). */
export const CHOICE_TTL_MS = 182 * 24 * 3600 * 1000;

/** Window event that opens the banner again (footer link). */
export const MANAGE_EVENT = 'skills:manage-cookies';

/**
 * @param {'accepted' | 'refused'} choice
 * @param {number} now
 * @returns {string}
 */
export function writeChoice(choice, now) {
  return JSON.stringify({ choice, date: now });
}

/**
 * The choice still valid, or null when the banner must ask (absent, unreadable, expired).
 * @param {string | null} raw
 * @param {number} now
 * @returns {'accepted' | 'refused' | null}
 */
export function readChoice(raw, now) {
  if (!raw) return null;
  let value;
  try {
    value = JSON.parse(raw);
  } catch {
    return null;
  }
  if (!value || typeof value !== 'object' || Array.isArray(value)) return null;
  const { choice, date } = value;
  if (choice !== 'accepted' && choice !== 'refused') return null;
  if (typeof date !== 'number' || date > now || now - date >= CHOICE_TTL_MS) return null;
  return choice;
}
