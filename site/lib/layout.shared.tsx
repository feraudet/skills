import type { BaseLayoutProps } from 'fumadocs-ui/layouts/shared';
import { repoUrl } from './shared';
import { i18n } from './i18n';

export function baseOptions(locale: string = i18n.defaultLanguage): BaseLayoutProps {
  return {
    i18n,
    nav: {
      title: (
        <span className="font-title flex items-center gap-2.5 text-[17px] font-extrabold tracking-tight">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/logo.svg" alt="" width={28} height={28} className="logo-mark" />
          feraudet / skills
        </span>
      ),
      url: `/${locale}/`,
    },
    githubUrl: repoUrl,
    themeSwitch: { enabled: false },
  };
}
