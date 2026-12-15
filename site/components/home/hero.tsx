import { CopyCommand } from '@/components/copy-command';
import type { Lang } from '@/lib/catalog';
import { uiText } from '@/lib/ui-text';

// Left-aligned title, one action (the marketplace command), the workshop illustration on the right.
export function Hero({ lang, title, intro }: { lang: Lang; title: string; intro: string }) {
  const t = uiText[lang];
  return (
    <section className="grid grid-cols-1 items-center gap-8 py-10 md:grid-cols-[1fr_1.2fr] md:gap-12 md:py-14">
      {/* min-w-0: the install command scrolls inside its box instead of widening the column on small screens */}
      <div className="flex min-w-0 flex-col gap-5">
        <h1 className="text-[38px] font-extrabold leading-[1.02] tracking-tight md:text-[52px]">{title}</h1>
        <p className="max-w-[46ch] text-[18px] leading-relaxed text-[var(--ink-soft)]">{intro}</p>
        <div className="flex flex-col gap-2">
          <CopyCommand command="/plugin marketplace add feraudet/skills" copyLabel={t.copy} copiedLabel={t.copied} />
          <p className="text-[14px] text-[var(--ink-soft)]">{t.installThen}</p>
        </div>
      </div>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img
        src="/img/home.webp"
        alt=""
        width={1600}
        height={900}
        className="aspect-video w-full rounded-[var(--radius-card)] bg-[var(--frame)] object-cover"
      />
    </section>
  );
}
