'use client';
import SearchDialog from '@/components/search';
import { RootProvider } from 'fumadocs-ui/provider/next';
import { i18n } from '@/lib/i18n';
import { i18nProvider, uiTranslations } from 'fumadocs-ui/i18n';
import { type ReactNode } from 'react';

const translations = i18n
  .translations()
  .extend(uiTranslations())
  .add({
    en: {
      displayName: 'English',
    },
    fr: {
      displayName: 'Français',
    'Search(search trigger)': 'Rechercher',
    'Search(search dialog)': 'Rechercher',
    'Open Search(search trigger)(aria-label)': 'Ouvrir la recherche',
    'Close Search(search dialog)(aria-label)': 'Fermer la recherche',
    'No results found(search dialog)': 'Aucun résultat',
    'Search failed(search dialog)': 'La recherche a échoué',
    'On this page(table of contents)': 'Sur cette page',
    'Table of Contents(inline table of contents)': 'Sommaire',
    'No Headings(table of contents)': 'Aucun titre',
    'Next Page(pagination)': 'Page suivante',
    'Previous Page(pagination)': 'Page précédente',
    'Copy Text(code block)(aria-label)': 'Copier le code',
    'Copied Text(code block)(aria-label)': 'Code copié',
    'Copy Anchor Link(heading anchor)(aria-label)': 'Copier le lien',
    'Copied Anchor Link(heading anchor)(aria-label)': 'Lien copié',
    'Open Sidebar(aria-label)': 'Ouvrir le menu',
    'Close Sidebar(aria-label)': 'Fermer le menu',
    'Open Sidebar(sidebar)(aria-label)': 'Ouvrir le menu',
    'Close Sidebar(sidebar)(aria-label)': 'Fermer le menu',
    'Collapse Sidebar(sidebar)(aria-label)': 'Replier le menu',
    'Show Sidebar(sidebar)': 'Afficher le menu',
    'Hide Sidebar(sidebar)': 'Masquer le menu',
    'Toggle Menu(home layout header)(aria-label)': 'Menu',
    'Choose a language(language switcher)': 'Choisir la langue',
    'Toggle Theme(theme switcher)(aria-label)': 'Changer de thème',
    'Light(theme switcher)(aria-label)': 'Clair',
    'Dark(theme switcher)(aria-label)': 'Sombre',
    'System(theme switcher)(aria-label)': 'Système',
    'Theme(site menu)': 'Thème',
    'Skip to Content(skip link)': 'Aller au contenu',
    'Page Not Found(404 not found page)': 'Page introuvable',
    'Back to Home(404 not found page)': "Retour à l'accueil",
    'The page you are looking for might have been removed, had its name changed, or is temporarily unavailable.(404 not found page)':
      "Cette page n'existe pas ou a changé d'adresse.",
    },
  });

export function Provider({ lang, children }: { lang: string; children: ReactNode }) {
  return (
    <RootProvider
      search={{ SearchDialog }}
      i18n={i18nProvider(translations, lang)}
      // Dark mode follows the system: next-themes sets the .dark class that Fumadocs' dark: styles and code
      // blocks need, and there is no theme switch (themeSwitch disabled in lib/layout.shared.tsx).
      theme={{ defaultTheme: 'system', enableSystem: true }}
    >
      {children}
    </RootProvider>
  );
}
