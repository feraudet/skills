import Link from 'next/link';
import type { ReactNode } from 'react';
import { CopyCommand } from '@/components/copy-command';
import { getCatalog, type Lang, type PluginEntry } from '@/lib/catalog';
import { repoUrl } from '@/lib/shared';
import { uiText } from '@/lib/ui-text';

// Plugin page: full-width illustration, title, tagline, install command, README in a reading column, aside, previous and next.
export function PluginPage({ lang, name, plugin, children }: { lang: Lang; name: string; plugin: PluginEntry; children: ReactNode }) {
  const t = uiText[lang];
  const category = getCatalog().categories.find((c) => c.id === plugin.category);
  return (
    <article className="flex flex-col gap-8 pb-12">
      <Link href={`/${lang}/#${plugin.category}`} className="mt-6 self-start font-title text-[14px] font-semibold text-[var(--ink-soft)] hover:text-[var(--ink)]">
        ← {t.allSkills}
      </Link>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={plugin.image}
        alt=""
        width={1600}
        height={900}
        className="h-[clamp(200px,36vw,440px)] w-full rounded-[var(--radius-card)] bg-[var(--frame)] object-cover"
      />
      <div className="grid gap-10 md:grid-cols-[minmax(0,66ch)_220px] md:justify-between">
        <div className="flex min-w-0 flex-col gap-5">
          <h1 className="text-[40px] font-extrabold leading-none tracking-tight md:text-[48px]">{name}</h1>
          <p className="text-[20px] leading-snug text-[var(--ink-soft)]">{plugin.tagline[lang]}</p>
          <div className="flex flex-col gap-2">
            <CopyCommand command={`/plugin install ${name}@feraudet`} copyLabel={t.copy} copiedLabel={t.copied} />
            {/* A visitor coming from a search engine or a shared link has not added the marketplace yet */}
            <p className="text-[14px] text-[var(--ink-soft)]">
              {t.firstTime} <code className="whitespace-nowrap font-mono text-[13px]">/plugin marketplace add feraudet/skills</code>
            </p>
          </div>
          <div className="prose prose-fd max-w-none text-[17px] [overflow-wrap:anywhere]">{children}</div>
        </div>
        <aside className="flex flex-col gap-5 self-start border-l-2 border-[var(--accent)] pl-4 font-title text-[15px]">
          <div>
            <h2 className="mb-1.5 text-[12px] font-bold uppercase tracking-[0.08em] text-[var(--accent-ink)]">{t.inThisPlugin}</h2>
            <ul className="flex flex-col gap-1 font-mono text-[14px]">
              {plugin.skills.map((s) => (
                <li key={s}>
                  <a
                    href={`${repoUrl}/blob/main/plugins/${name}/skills/${s}/SKILL.md`}
                    className="underline decoration-[var(--rule)] underline-offset-4 hover:decoration-[var(--ink)]"
                  >
                    /{s}
                  </a>
                </li>
              ))}
            </ul>
          </div>
          {category && (
            <div>
              <h2 className="mb-1.5 text-[12px] font-bold uppercase tracking-[0.08em] text-[var(--accent-ink)]">{t.category}</h2>
              <Link href={`/${lang}/#${category.id}`} className="underline decoration-[var(--rule)] underline-offset-4 hover:decoration-[var(--ink)]">
                {category.label[lang]}
              </Link>
            </div>
          )}
          <div>
            <h2 className="mb-1.5 text-[12px] font-bold uppercase tracking-[0.08em] text-[var(--accent-ink)]">{t.source}</h2>
            <a href={`${repoUrl}/tree/main/plugins/${name}`} className="underline decoration-[var(--rule)] underline-offset-4 hover:decoration-[var(--ink)]">
              {t.sourceLink}
            </a>
            <p className="mt-1 text-[13px] text-[var(--ink-soft)]">
              {t.version} {plugin.version}
            </p>
          </div>
        </aside>
      </div>
      <nav className="flex justify-between gap-4 border-t-2 border-[var(--ink)] pt-4 font-title text-[16px] font-bold">
        {plugin.prev ? <Link href={`/${lang}/${plugin.prev}/`}>← {plugin.prev}</Link> : <span />}
        {plugin.next ? <Link href={`/${lang}/${plugin.next}/`}>{plugin.next} →</Link> : <span />}
      </nav>
    </article>
  );
}
