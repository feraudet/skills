import { getCatalog, type Lang } from '@/lib/catalog';
import { PluginCard } from './plugin-card';

// One section per category of scripts/categories.json, in its order.
export function Gallery({ lang }: { lang: Lang }) {
  const { categories, plugins } = getCatalog();
  return (
    <div className="flex flex-col gap-12">
      {categories.map((c) => (
        <section key={c.id} id={c.id} aria-labelledby={`h-${c.id}`} className="scroll-mt-24">
          <h2 id={`h-${c.id}`} className="mb-5 flex items-baseline gap-3 border-b-2 border-[var(--ink)] pb-2 text-[26px] font-extrabold">
            {c.label[lang]}
            <span className="font-[family-name:var(--font-body)] text-[15px] font-normal text-[var(--ink-soft)]">
              {c.plugins.length}
            </span>
          </h2>
          <div className="grid grid-cols-[repeat(auto-fill,minmax(250px,1fr))] gap-5">
            {c.plugins.map((n) => (
              <PluginCard key={n} lang={lang} name={n} plugin={plugins[n]} />
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
