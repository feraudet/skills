// llms.txt and llms-full.txt of the site, following https://llmstxt.org:
// an H1 title, a blockquote summary, then sections of links. English only (default language of the site).

/**
 * @typedef {{ title: string, summary: string, siteUrl: string, repoUrl: string, marketplace: string }} Site
 * @typedef {{ label: string, plugins: string[] }} Category
 * @typedef {{ name: string, dir: string, description: string }} Skill
 * @typedef {{ tagline: string, description: string, version: string, skills: Skill[] }} Plugin
 */

/**
 * Replaces {plugins} and {skills} in the summary by the real counts.
 * @param {string} summary
 * @param {Record<string, Plugin>} plugins
 */
export function fillCounts(summary, plugins) {
  const list = Object.values(plugins);
  const skills = list.reduce((n, p) => n + p.skills.length, 0);
  return summary.replaceAll('{plugins}', String(list.length)).replaceAll('{skills}', String(skills));
}

/** @param {Site} site */
function header(site, plugins) {
  const repoPath = new URL(site.repoUrl).pathname.slice(1);
  return [
    `# ${site.title}`,
    '',
    `> ${fillCounts(site.summary, plugins)}`,
    '',
    '## Install',
    `- Add the marketplace once: \`/plugin marketplace add ${repoPath}\``,
    `- Then install a plugin: \`/plugin install <plugin>@${site.marketplace}\``,
    `- Source code (MIT license): ${site.repoUrl}`,
    `- Website: ${site.siteUrl}/en/`,
  ];
}

const end = (lines) => lines.join('\n').replace(/\n+$/, '') + '\n';

/**
 * @param {Site} site
 * @param {Category[]} categories
 * @param {Record<string, Plugin>} plugins
 */
export function buildLlmsTxt(site, categories, plugins) {
  const lines = header(site, plugins);
  lines.push(`- Details of every plugin and skill: ${site.siteUrl}/llms-full.txt`, '');
  for (const c of categories) {
    lines.push(`## ${c.label}`);
    for (const name of c.plugins) lines.push(`- [${name}](${site.siteUrl}/en/${name}/): ${plugins[name].tagline}`);
    lines.push('');
  }
  return end(lines);
}

/**
 * @param {Site} site
 * @param {Category[]} categories
 * @param {Record<string, Plugin>} plugins
 */
export function buildLlmsFullTxt(site, categories, plugins) {
  const lines = header(site, plugins);
  lines.push('');
  for (const c of categories) {
    lines.push(`## ${c.label}`, '');
    for (const name of c.plugins) {
      const p = plugins[name];
      lines.push(
        `### ${name}`,
        '',
        p.description,
        '',
        `- Page: ${site.siteUrl}/en/${name}/`,
        `- Install: \`/plugin install ${name}@${site.marketplace}\``,
        `- Version: ${p.version}`,
        '',
        'Skills:',
        '',
      );
      for (const s of p.skills) {
        const url = `${site.repoUrl}/blob/main/plugins/${name}/skills/${s.dir}/SKILL.md`;
        lines.push(`- [${s.name}](${url}): ${s.description}`);
      }
      lines.push('');
    }
  }
  return end(lines);
}
