import { source } from '@/lib/source';
import { createFromSource } from 'fumadocs-core/search/server';

export const revalidate = false;

// One index per language (default multilingual tokenizer), filtered by the locale sent by the search dialog.
export const { staticGET: GET } = createFromSource(source);
