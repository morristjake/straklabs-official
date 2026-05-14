// Lighthouse runner — boots preview server, audits every public route, writes JSON + summary.
import { spawn } from 'node:child_process';
import { mkdir, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const REPORTS = path.join(root, 'reports', 'lighthouse');

const PAGES = [
  { name: 'home', path: '/' },
  { name: 'how-it-works', path: '/how-it-works' },
  { name: 'our-data', path: '/our-data' },
  { name: 'solutions', path: '/solutions' },
  { name: 'pricing', path: '/pricing' },
  { name: 'about', path: '/about' },
  { name: 'terms', path: '/terms' },
  { name: 'privacy', path: '/privacy' },
  { name: 'refund', path: '/refund' },
];

const PORT = 4322;

function waitFor(url, timeoutMs = 30000) {
  const start = Date.now();
  return new Promise((resolve, reject) => {
    (async function poll() {
      try {
        const res = await fetch(url);
        if (res.ok) return resolve();
      } catch {}
      if (Date.now() - start > timeoutMs) return reject(new Error('preview server did not start'));
      setTimeout(poll, 500);
    })();
  });
}

async function main() {
  await mkdir(REPORTS, { recursive: true });

  console.log('Starting preview server...');
  const server = spawn('npx', ['astro', 'preview', '--port', String(PORT)], {
    cwd: root,
    stdio: ['ignore', 'pipe', 'pipe'],
    shell: process.platform === 'win32',
  });

  try {
    await waitFor(`http://localhost:${PORT}/`);
    console.log(`Preview server ready at http://localhost:${PORT}`);

    const { default: lighthouse } = await import('lighthouse');
    const chromeLauncher = await import('chrome-launcher');
    const chrome = await chromeLauncher.launch({
      chromeFlags: ['--headless=new', '--no-sandbox', '--disable-gpu'],
    });

    const config = {
      logLevel: 'error',
      output: 'json',
      port: chrome.port,
      onlyCategories: ['performance', 'accessibility', 'best-practices', 'seo'],
      formFactor: 'desktop',
      screenEmulation: { mobile: false, width: 1366, height: 768, deviceScaleFactor: 1, disabled: false },
      throttling: { rttMs: 40, throughputKbps: 10240, cpuSlowdownMultiplier: 1, requestLatencyMs: 0, downloadThroughputKbps: 0, uploadThroughputKbps: 0 },
    };

    const summary = [];

    for (const page of PAGES) {
      const url = `http://localhost:${PORT}${page.path}`;
      console.log(`Auditing ${page.name}: ${url}`);
      try {
        const runnerResult = await lighthouse(url, config);
        const scores = {
          performance: Math.round((runnerResult.lhr.categories.performance.score ?? 0) * 100),
          accessibility: Math.round((runnerResult.lhr.categories.accessibility.score ?? 0) * 100),
          'best-practices': Math.round((runnerResult.lhr.categories['best-practices'].score ?? 0) * 100),
          seo: Math.round((runnerResult.lhr.categories.seo.score ?? 0) * 100),
        };
        summary.push({ page: page.name, path: page.path, ...scores });
        await writeFile(
          path.join(REPORTS, `${page.name}.json`),
          JSON.stringify(runnerResult.lhr, null, 2),
        );
        console.log(`  Perf:${scores.performance} A11y:${scores.accessibility} BP:${scores['best-practices']} SEO:${scores.seo}`);
      } catch (err) {
        console.error(`  FAILED: ${err.message}`);
        summary.push({ page: page.name, path: page.path, error: err.message });
      }
    }

    await chrome.kill();
    await writeFile(path.join(REPORTS, 'summary.json'), JSON.stringify(summary, null, 2));

    let md = '# Lighthouse Summary\n\n';
    md += '| Page | Perf | A11y | BP | SEO |\n|------|------|------|----|-----|\n';
    for (const s of summary) {
      if (s.error) md += `| ${s.page} | — | — | — | — | (${s.error}) |\n`;
      else md += `| ${s.page} | ${s.performance} | ${s.accessibility} | ${s['best-practices']} | ${s.seo} |\n`;
    }
    await writeFile(path.join(REPORTS, 'summary.md'), md);

    console.log('\n' + md);
  } finally {
    server.kill();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
