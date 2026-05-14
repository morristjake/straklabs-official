// Playwright screenshot runner — 9 pages × 3 breakpoints = 27 PNGs.
import { spawn } from 'node:child_process';
import { mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(root, 'screenshots');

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

const BREAKPOINTS = [
  { name: '375', width: 375, height: 812 },
  { name: '768', width: 768, height: 1024 },
  { name: '1280', width: 1280, height: 800 },
];

const PORT = 4323;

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
  await mkdir(OUT, { recursive: true });

  console.log('Starting preview server...');
  const server = spawn('npx', ['astro', 'preview', '--port', String(PORT)], {
    cwd: root,
    stdio: ['ignore', 'pipe', 'pipe'],
    shell: process.platform === 'win32',
  });

  try {
    await waitFor(`http://localhost:${PORT}/`);
    console.log(`Preview ready at http://localhost:${PORT}`);

    const { chromium } = await import('playwright');
    const browser = await chromium.launch();
    let count = 0;

    for (const bp of BREAKPOINTS) {
      const ctx = await browser.newContext({ viewport: { width: bp.width, height: bp.height } });
      const page = await ctx.newPage();
      for (const p of PAGES) {
        const url = `http://localhost:${PORT}${p.path}`;
        await page.goto(url, { waitUntil: 'networkidle' });
        await page.waitForTimeout(400);
        const file = path.join(OUT, `${p.name}-${bp.name}.png`);
        await page.screenshot({ path: file, fullPage: true });
        count++;
        console.log(`  ${p.name}-${bp.name}.png`);
      }
      await ctx.close();
    }
    await browser.close();
    console.log(`\n${count} screenshots written to ${OUT}`);
  } finally {
    server.kill();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
