import { ImageResponse } from 'next/og';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { getCatalog, asLang } from '@/lib/catalog';
import { i18n } from '@/lib/i18n';
import { source } from '@/lib/source';

// Open Graph image (1200x630) of each page, built at export time: /og/<lang>/<name>.png.
// The text is set by code, never by the image model. The illustration is a JPEG copy made by scripts/illustrate.py.
export const dynamic = 'force-static';

const size = { width: 1200, height: 630 };

// Cuts a long text on a word boundary, never in the middle of a word.
function shorten(text: string, max: number): string {
  if (text.length <= max) return text;
  const cut = text.slice(0, max);
  return `${cut.slice(0, cut.lastIndexOf(' ')).replace(/[\s,:;]+$/, '')}…`;
}

export function generateStaticParams() {
  const names = ['home', ...Object.keys(getCatalog().plugins)];
  return i18n.languages.flatMap((lang) => names.map((name) => ({ lang, file: `${name}.png` })));
}

export async function GET(_req: Request, { params }: { params: Promise<{ lang: string; file: string }> }) {
  const { lang: rawLang, file } = await params;
  const lang = asLang(rawLang);
  const name = file.replace(/\.png$/, '');
  const plugin = getCatalog().plugins[name];
  const home = source.getPage([], lang);
  const title = plugin ? name : (home?.data.title ?? 'feraudet / skills');
  const subtitle = plugin ? plugin.tagline[lang] : (home?.data.description ?? '');

  const root = process.cwd();
  const [image, bold, semi] = await Promise.all([
    readFile(join(root, 'assets/og', `${name}.jpg`)),
    readFile(join(root, 'assets/fonts/BricolageGrotesque-800.ttf')),
    readFile(join(root, 'assets/fonts/BricolageGrotesque-600.ttf')),
  ]);
  const src = `data:image/jpeg;base64,${image.toString('base64')}`;

  return new ImageResponse(
    (
      <div style={{ display: 'flex', width: '100%', height: '100%', background: '#F4EFE6', color: '#1F3A5F' }}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={src} width={760} height={630} style={{ objectFit: 'cover' }} alt="" />
        <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', padding: '48px 40px', width: 440 }}>
          <div style={{ display: 'flex', fontFamily: 'Bricolage', fontWeight: 600, fontSize: 24 }}>feraudet / skills</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
            <div style={{ display: 'flex', fontFamily: 'Bricolage', fontWeight: 800, fontSize: plugin ? 56 : 46, lineHeight: 1.02 }}>{title}</div>
            <div style={{ display: 'flex', fontFamily: 'Bricolage', fontWeight: 600, fontSize: 26, lineHeight: 1.3, color: '#3D5470' }}>
              {shorten(subtitle, 110)}
            </div>
          </div>
          <div style={{ display: 'flex', width: 64, height: 8, background: '#E4572E' }} />
        </div>
      </div>
    ),
    {
      ...size,
      fonts: [
        { name: 'Bricolage', data: bold, weight: 800, style: 'normal' },
        { name: 'Bricolage', data: semi, weight: 600, style: 'normal' },
      ],
    },
  );
}
