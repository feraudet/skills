import Link from 'next/link';
import type { Lang, PluginEntry } from '@/lib/catalog';

// The whole card is the link. The illustration keeps its cream paper in dark mode.
export function PluginCard({ lang, name, plugin }: { lang: Lang; name: string; plugin: PluginEntry }) {
  return (
    <Link
      href={`/${lang}/${name}/`}
      className="group flex flex-col overflow-hidden rounded-[var(--radius-card)] border border-[var(--rule)] bg-[var(--card)] transition-colors duration-[var(--speed)] hover:border-[var(--ink)]"
    >
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src={plugin.image}
        alt=""
        width={1600}
        height={900}
        loading="lazy"
        className="aspect-video w-full bg-[var(--frame)] object-cover"
      />
      <div className="flex flex-col gap-1 px-4 pb-4 pt-3">
        <h3 className="text-[18px] font-bold text-[var(--ink)] group-hover:underline group-hover:decoration-[var(--accent)] group-hover:decoration-2 group-hover:underline-offset-4">
          {name}
        </h3>
        <p className="text-[15px] leading-snug text-[var(--ink-soft)]">{plugin.tagline[lang]}</p>
      </div>
    </Link>
  );
}
