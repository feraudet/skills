import { HomeLayout } from 'fumadocs-ui/layouts/home';
import { SiteFooter } from '@/components/site-footer';
import { ConsentBanner } from '@/components/consent';
import { asLang } from '@/lib/catalog';
import { uiText } from '@/lib/ui-text';
import { baseOptions } from '@/lib/layout.shared';
import type { ReactNode } from 'react';

export default async function Layout({
  params,
  children,
}: {
  params: Promise<{ lang: string }>;
  children: ReactNode;
}) {
  const { lang } = await params;
  const l = asLang(lang);
  const t = uiText[l];
  return (
    <HomeLayout {...baseOptions(lang)}>
      {children}
      <SiteFooter lang={lang} />
      <ConsentBanner
        lang={l}
        t={{
          label: t.cookiesLabel,
          text: t.cookiesText,
          more: t.cookiesMore,
          accept: t.cookiesAccept,
          refuse: t.cookiesRefuse,
        }}
      />
    </HomeLayout>
  );
}
