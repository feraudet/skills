import Link from 'next/link';
import { asLang } from '@/lib/catalog';
import { repoUrl } from '@/lib/shared';
import { uiText } from '@/lib/ui-text';
import { ManageCookies } from '@/components/consent';

export function SiteFooter({ lang }: { lang: string }) {
  const l = asLang(lang);
  const t = uiText[l];
  return (
    <footer className="mx-auto mt-auto w-full max-w-[1200px] px-4 md:px-6">
      <div className="flex flex-wrap gap-x-6 gap-y-2 border-t-2 border-[var(--ink)] py-5 font-title text-[14px]">
        <span>{t.license}</span>
        <a href={repoUrl} className="hover:underline">
          GitHub feraudet/skills
        </a>
        <Link href={`/${l}/legal/`} className="hover:underline">
          {t.legal}
        </Link>
        <Link href={`/${l}/privacy/`} className="hover:underline">
          {t.privacy}
        </Link>
        <ManageCookies label={t.cookiesManage} />
      </div>
    </footer>
  );
}
