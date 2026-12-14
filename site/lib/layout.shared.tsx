import type { BaseLayoutProps } from 'fumadocs-ui/layouts/shared';
import { appName, repoUrl } from './shared';
import { i18n } from './i18n';

export function baseOptions(locale: string = i18n.defaultLanguage): BaseLayoutProps {
  return {
    i18n,
    nav: {
      title: appName,
      url: `/${locale}/`,
    },
    githubUrl: repoUrl,
  };
}
