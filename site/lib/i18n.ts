import { defineI18n } from 'fumadocs-core/i18n';

// English is the default language. The site is a static export (GitHub Pages): no proxy runs,
// so every URL keeps its language prefix (/en/..., /fr/...). site/public/index.html redirects / to /en/.
export const i18n = defineI18n({
  defaultLanguage: 'en',
  languages: ['en', 'fr'],
  parser: 'dot',
});
