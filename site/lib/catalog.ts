import data from './catalog.generated.json';

export type Lang = 'en' | 'fr';
export type Localized = Record<Lang, string>;

export interface PluginEntry {
  tagline: Localized;
  description: Localized;
  category: string;
  image: string;
  skills: string[];
  version: string;
  prev: string | null;
  next: string | null;
}

export interface Category {
  id: string;
  label: Localized;
  plugins: string[];
}

export interface Catalog {
  categories: Category[];
  plugins: Record<string, PluginEntry>;
}

// Written by scripts/build-catalog.mjs: never edit catalog.generated.json by hand.
export function getCatalog(): Catalog {
  return data as Catalog;
}

export function getPlugin(name: string): PluginEntry | undefined {
  return getCatalog().plugins[name];
}

export function asLang(lang: string): Lang {
  return lang === 'fr' ? 'fr' : 'en';
}
