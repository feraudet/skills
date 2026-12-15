import type { Lang } from './catalog';

// Short interface labels of the showcase pages. Longer texts live in content/skills/*.mdx.
export const uiText: Record<Lang, Record<string, string>> = {
  en: {
    copy: 'Copy',
    copied: 'Copied',
    inThisPlugin: 'In this plugin',
    category: 'Category',
    source: 'Source',
    sourceLink: 'Code on GitHub',
    version: 'Version',
    previous: 'Previous',
    next: 'Next',
    allSkills: 'All skills',
    legal: 'Legal notice',
    privacy: 'Privacy',
    license: 'MIT license',
    installThen: 'Then install a plugin from the list below.',
    firstTime: 'First time? Add the marketplace first:',
  },
  fr: {
    copy: 'Copier',
    copied: 'Copié',
    inThisPlugin: 'Dans ce plugin',
    category: 'Catégorie',
    source: 'Source',
    sourceLink: 'Code sur GitHub',
    version: 'Version',
    previous: 'Précédent',
    next: 'Suivant',
    allSkills: 'Tous les skills',
    legal: 'Mentions légales',
    privacy: 'Confidentialité',
    license: 'Licence MIT',
    installThen: 'Installe ensuite un plugin de la liste ci-dessous.',
    firstTime: 'Première fois ? Ajoute d’abord la marketplace :',
  },
};
