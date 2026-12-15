import { source } from '@/lib/source';
import { Hero } from '@/components/home/hero';
import { Gallery } from '@/components/home/gallery';
import { PluginPage } from '@/components/plugin/plugin-page';
import { asLang, getPlugin } from '@/lib/catalog';
import { notFound } from 'next/navigation';
import { getMDXComponents } from '@/components/mdx';
import type { Metadata } from 'next';
import { createRelativeLink } from 'fumadocs-ui/mdx';
import { appName } from '@/lib/shared';
import { i18n } from '@/lib/i18n';

type Props = { params: Promise<{ lang: string; slug?: string[] }> };

export default async function Page(props: Props) {
  const params = await props.params;
  const page = source.getPage(params.slug, params.lang);
  if (!page) notFound();
  const lang = asLang(params.lang);
  const name = params.slug?.join('/') ?? '';

  // Home: hero (title and intro from content/skills/index*.mdx) and gallery.
  if (!name) {
    return (
      <main className="mx-auto w-full max-w-[1200px] px-4 pb-16 md:px-6">
        <Hero lang={lang} title={page.data.title} intro={page.data.description ?? ''} />
        <Gallery lang={lang} />
      </main>
    );
  }

  const { body: MDX } = await page.data.load();
  const content = (
    <MDX
      components={getMDXComponents({
        a: createRelativeLink(source, page),
      })}
    />
  );

  const plugin = getPlugin(name);
  if (plugin) {
    return (
      <main className="mx-auto w-full max-w-[1200px] px-4 md:px-6">
        <PluginPage lang={lang} name={name} plugin={plugin}>
          {content}
        </PluginPage>
      </main>
    );
  }

  // Text pages (legal notice, privacy): one reading column.
  return (
    <main className="mx-auto w-full max-w-[72ch] px-4 py-10 md:px-6">
      <h1 className="mb-6 text-[40px] font-extrabold leading-none tracking-tight">{page.data.title}</h1>
      <div className="prose prose-fd max-w-none text-[17px] [overflow-wrap:anywhere]">{content}</div>
    </main>
  );
}

export async function generateStaticParams() {
  return source.generateParams();
}

export async function generateMetadata(props: Props): Promise<Metadata> {
  const params = await props.params;
  const page = source.getPage(params.slug, params.lang);
  if (!page) notFound();

  const path = params.slug?.length ? `${params.slug.join('/')}/` : '';
  const name = params.slug?.join('/') ?? '';
  // Pages without an illustration of their own (legal, privacy) share the home image.
  const ogName = getPlugin(name) ? name : 'home';
  const title = `${page.data.title} | ${appName}`;
  return {
    title,
    description: page.data.description,
    openGraph: {
      title,
      description: page.data.description,
      url: `/${params.lang}/${path}`,
      siteName: appName,
      locale: params.lang === 'fr' ? 'fr_FR' : 'en_US',
      type: 'website',
      images: [{ url: `/og/${params.lang}/${ogName}.png`, width: 1200, height: 630 }],
    },
    twitter: { card: 'summary_large_image' },
    alternates: {
      canonical: `/${params.lang}/${path}`,
      languages: Object.fromEntries(i18n.languages.map((l) => [l, `/${l}/${path}`])),
    },
  };
}
