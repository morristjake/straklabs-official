// Build script: compress founder photo + render OG image.
// Runs at predev/prebuild. Idempotent.
import sharp from 'sharp';
import { existsSync, statSync, mkdirSync } from 'node:fs';
import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PUB = path.join(root, 'public');

async function compressFounderPhoto() {
  const src = path.join(PUB, 'founderjake.png');
  if (!existsSync(src)) return;
  const before = statSync(src).size;
  // Resize to 720px max edge, keep PNG with palette compression
  const buf = await sharp(src)
    .resize({ width: 720, height: 720, fit: 'cover', position: 'centre' })
    .png({ compressionLevel: 9, palette: true, quality: 88 })
    .toBuffer();
  await writeFile(src, buf);
  const after = statSync(src).size;
  console.log(`founderjake.png: ${(before / 1024).toFixed(0)}KB → ${(after / 1024).toFixed(0)}KB`);
}

async function buildOgImage() {
  const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" width="1200" height="630">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#08080F"/>
      <stop offset="100%" stop-color="#141424"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#818CF8"/>
      <stop offset="100%" stop-color="#C4B5FD"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="0%" r="60%">
      <stop offset="0%" stop-color="#6366F1" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#6366F1" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" x="0" y="0" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="1" fill="rgba(255,255,255,0.04)"/>
    </pattern>
  </defs>
  <rect width="1200" height="630" fill="url(#bg)"/>
  <rect width="1200" height="630" fill="url(#dots)"/>
  <rect width="1200" height="630" fill="url(#glow)"/>
  <g transform="translate(80,140)">
    <g transform="translate(0,0)">
      <rect width="56" height="56" rx="12" fill="url(#accent)"/>
      <text x="28" y="38" text-anchor="middle" font-family="Inter, system-ui, sans-serif" font-size="32" font-weight="800" fill="#0E0E1A">S</text>
      <text x="76" y="38" font-family="Inter, system-ui, sans-serif" font-size="28" font-weight="700" fill="#EEEEF8" letter-spacing="-0.5">StrakLabs</text>
    </g>
    <text y="160" font-family="Inter, system-ui, sans-serif" font-size="88" font-weight="800" fill="#EEEEF8" letter-spacing="-3">Hand-Verified</text>
    <text y="252" font-family="Inter, system-ui, sans-serif" font-size="88" font-weight="800" fill="url(#accent)" letter-spacing="-3">B2B Leads.</text>
    <text y="324" font-family="Inter, system-ui, sans-serif" font-size="28" font-weight="500" fill="#9898B8" letter-spacing="-0.2">Delivered. One-time CSV. No subscriptions.</text>
    <g transform="translate(0,400)">
      <rect width="180" height="48" rx="8" fill="#6366F1"/>
      <text x="90" y="32" text-anchor="middle" font-family="Inter, system-ui, sans-serif" font-size="18" font-weight="600" fill="#fff">Get Started →</text>
      <text x="208" y="32" font-family="Inter, system-ui, sans-serif" font-size="16" font-weight="500" fill="#9898B8">straklabs.com</text>
    </g>
  </g>
</svg>`;
  const pngPath = path.join(PUB, 'og-image.png');
  await sharp(Buffer.from(svg)).png({ compressionLevel: 9 }).toFile(pngPath);
  const size = statSync(pngPath).size;
  console.log(`og-image.png: ${(size / 1024).toFixed(0)}KB at 1200×630`);
}

async function buildFavicons() {
  const svg = `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#818CF8"/>
      <stop offset="100%" stop-color="#A78BFA"/>
    </linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="rgba(255,255,255,0.25)"/>
      <stop offset="50%" stop-color="rgba(255,255,255,0)"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="14" fill="url(#g)"/>
  <rect width="64" height="64" rx="14" fill="url(#shine)"/>
  <path d="M24 18 Q22 18 22 22 L22 28 Q22 32 28 32 L36 32 Q42 32 42 36 Q42 40 38 40 L20 40" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
  <circle cx="48" cy="20" r="3" fill="#10B981"/>
</svg>`;
  await writeFile(path.join(PUB, 'favicon.svg'), svg);

  const apple = await sharp(Buffer.from(svg)).resize(180, 180).png().toBuffer();
  await writeFile(path.join(PUB, 'apple-touch-icon.png'), apple);

  const fav32 = await sharp(Buffer.from(svg)).resize(32, 32).png().toBuffer();
  await writeFile(path.join(PUB, 'favicon-32.png'), fav32);
  console.log('favicon.svg + apple-touch-icon.png + favicon-32.png written');
}

async function main() {
  if (!existsSync(PUB)) mkdirSync(PUB, { recursive: true });
  await compressFounderPhoto();
  await buildOgImage();
  await buildFavicons();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
