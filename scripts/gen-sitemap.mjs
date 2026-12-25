#!/usr/bin/env node
// Regenerates sitemap.xml with ACCURATE per-file lastmod dates from git history.
// Why: the hand-maintained sitemap froze every lastmod at 2026-11-11, telling
// Google nothing changed while CR-010/011 materially rewrote every page in
// December - suppressing re-crawl priority exactly when re-evaluation mattered.
// Google uses accurate lastmod for crawl scheduling; stale dates are worse than
// none. Run after any content change: node scripts/gen-sitemap.mjs
import { execFileSync } from 'child_process';
import { readdirSync, writeFileSync } from 'fs';

const files = readdirSync('.').filter((f) => f.endsWith('.html') && f !== 'index.html').sort();
const lastmodOf = (f) => {
  try {
    return execFileSync('git', ['log', '-1', '--format=%cs', '--', f], { encoding: 'utf8' }).trim();
  } catch {
    return null;
  }
};

let newest = '2026-01-01';
const entries = [];
for (const f of files) {
  const lm = lastmodOf(f);
  if (!lm) continue;
  if (lm > newest) newest = lm;
  entries.push(`  <url><loc>https://fasttrack.vieschool.com/${f}</loc><lastmod>${lm}</lastmod></url>`);
}
// homepage mirrors the freshest content date - it links everything
entries.unshift(`  <url><loc>https://fasttrack.vieschool.com/</loc><lastmod>${newest}</lastmod></url>`);

writeFileSync('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${entries.join('\n')}
</urlset>
`);
console.log(`sitemap.xml regenerated: ${entries.length} urls, newest lastmod ${newest}`);
