'use client';

import Link from 'next/link';
import { useEffect, useRef, useState } from 'react';
import { CHOICE_KEY, GA4_ID, MANAGE_EVENT, readChoice, writeChoice } from '@/lib/consent.mjs';

type Choice = 'accepted' | 'refused';

interface BannerText {
  label: string;
  text: string;
  more: string;
  accept: string;
  refuse: string;
}

declare global {
  interface Window {
    dataLayer?: unknown[];
    gtag?: (...args: unknown[]) => void;
  }
}

function load(): Choice | null {
  try {
    return readChoice(localStorage.getItem(CHOICE_KEY), Date.now());
  } catch {
    return null;
  }
}

function keep(choice: Choice) {
  try {
    localStorage.setItem(CHOICE_KEY, writeChoice(choice, Date.now()));
  } catch {
    // Storage blocked (private browsing): the banner will ask again on the next page.
  }
}

// Google Analytics loads only here, after "Accept" or a consent still valid.
function loadAnalytics() {
  if (window.gtag) return;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function gtag() {
    // gtag.js expects the arguments object itself, not an array.
    // eslint-disable-next-line prefer-rest-params
    window.dataLayer!.push(arguments);
  };
  window.gtag('js', new Date());
  window.gtag('config', GA4_ID);
  const script = document.createElement('script');
  script.async = true;
  script.src = `https://www.googletagmanager.com/gtag/js?id=${GA4_ID}`;
  document.head.appendChild(script);
}

// Consent withdrawn: delete the _ga* cookies on every possible domain.
// Returns true when a reload is needed to unload gtag.js.
function removeAnalytics(): boolean {
  // Stop gtag.js first: otherwise it writes _ga_<id> again before the reload (seen on 2026-12-16).
  window.gtag?.('consent', 'update', { analytics_storage: 'denied' });
  const names = document.cookie
    .split(';')
    .map((c) => c.split('=')[0].trim())
    .filter((n) => n.startsWith('_ga'));
  const host = location.hostname;
  const domains = ['', host, `.${host}`, `.${host.split('.').slice(-2).join('.')}`];
  for (const name of names) {
    for (const domain of domains) {
      document.cookie = `${name}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/${domain ? `; domain=${domain}` : ''}`;
    }
  }
  return names.length > 0 || Boolean(window.gtag);
}

/** Consent banner: "Refuse" and "Accept" have the same visual weight. */
export function ConsentBanner({ lang, t }: { lang: string; t: BannerText }) {
  const [visible, setVisible] = useState(false);
  const first = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    const choice = load();
    if (choice === 'accepted') loadAnalytics();
    else if (choice === null) setVisible(true);
    const open = () => setVisible(true);
    window.addEventListener(MANAGE_EVENT, open);
    return () => window.removeEventListener(MANAGE_EVENT, open);
  }, []);

  useEffect(() => {
    if (visible) first.current?.focus({ preventScroll: true });
  }, [visible]);

  function accept() {
    keep('accepted');
    setVisible(false);
    loadAnalytics();
  }

  function refuse() {
    keep('refused');
    setVisible(false);
    if (removeAnalytics()) location.reload();
  }

  if (!visible) return null;
  return (
    <section
      aria-label={t.label}
      className="fixed bottom-4 left-1/2 z-50 flex w-[min(44rem,calc(100%-2rem))] -translate-x-1/2 flex-wrap items-center gap-x-5 gap-y-3 rounded-[var(--radius-card)] border-2 border-[var(--ink)] bg-[var(--card)] px-4 py-3 text-[15px] text-[var(--ink)] shadow-[4px_4px_0_var(--ink)]"
    >
      <p className="m-0 min-w-0 flex-[1_1_18rem]">
        {t.text}{' '}
        <Link href={`/${lang}/privacy/`} className="underline decoration-[var(--accent)] underline-offset-2">
          {t.more}
        </Link>
      </p>
      <div className="flex gap-3 font-title">
        <button
          ref={first}
          type="button"
          onClick={refuse}
          className="min-w-[6.5rem] rounded-[var(--radius-control)] border-2 border-[var(--ink)] bg-[var(--paper)] px-4 py-2 font-semibold hover:bg-[var(--ink)] hover:text-[var(--paper)]"
        >
          {t.refuse}
        </button>
        <button
          type="button"
          onClick={accept}
          className="min-w-[6.5rem] rounded-[var(--radius-control)] border-2 border-[var(--ink)] bg-[var(--paper)] px-4 py-2 font-semibold hover:bg-[var(--ink)] hover:text-[var(--paper)]"
        >
          {t.accept}
        </button>
      </div>
    </section>
  );
}

/** Footer link that opens the banner again. */
export function ManageCookies({ label }: { label: string }) {
  return (
    <button
      type="button"
      className="cursor-pointer hover:underline"
      onClick={() => window.dispatchEvent(new Event(MANAGE_EVENT))}
    >
      {label}
    </button>
  );
}
