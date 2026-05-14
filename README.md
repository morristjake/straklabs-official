# StrakLabs Website

Marketing site for [straklabs.com](https://straklabs.com). Astro v4 + TypeScript + Tailwind, static output, deployed to Cloudflare Pages.

## Local development

```bash
npm install
npm run dev
# → http://localhost:4321
```

## Build

```bash
npm run build
# → output in /dist
```

```bash
npm run preview
# → preview production build locally
```

## Deploy to Cloudflare Pages

1. Push this repo to GitHub.
2. In the Cloudflare dashboard, go to **Workers & Pages → Create → Pages → Connect to Git**.
3. Pick this repo, set:
   - **Framework preset:** Astro
   - **Build command:** `npm run build`
   - **Build output directory:** `dist`
   - **Root directory:** `/`
4. Add an environment variable: `NODE_VERSION=20`.
5. Deploy. First build runs in ~1–2 minutes.

### Custom domain

In Cloudflare DNS, point `straklabs.com` (and `www`) to your `<project>.pages.dev` via CNAME. Cloudflare Pages will issue an SSL cert automatically.

## Replace Stripe payment links

Three placeholder strings live in `src/lib/site.ts` and the pricing page:

- `REPLACE_SAMPLER_LINK`
- `REPLACE_STANDARD_LINK`
- `REPLACE_PREMIUM_LINK`

Search the repo for those tokens and replace each with the real Stripe payment link URL.

```bash
# Quick check
grep -r "REPLACE_" src/
```

The current placeholder format is `https://buy.stripe.com/REPLACE_*_LINK` — keep the same URL shape when replacing.

## Project structure

```
src/
  pages/        — one .astro file per route
  layouts/      — BaseLayout (nav + footer + SEO shell)
  components/   — reusable UI (Button, Card, PricingCard, etc.)
  lib/site.ts   — site config (name, URL, email, NAV_LINKS, STRIPE_LINKS)
  styles/       — global.css (Tailwind layers + tokens)
public/         — favicon, og-image, robots.txt
```

## Pages

- `/` — Home
- `/how-it-works` — Five-stage build process
- `/our-data` — Data sources, compliance, quality
- `/solutions` — Use cases by buyer type
- `/pricing` — Tiers, niches, FAQ
- `/about` — Founder story (Jake)
- `/terms`, `/privacy`, `/refund` — Legal

## Design tokens

All design tokens live in `tailwind.config.mjs` and `src/styles/global.css`. Use Tailwind utilities — do not introduce ad-hoc colors. Background tones: `bg`, `bg-2`, `bg-3`. Text tones: `ink`, `ink-2`, `ink-3`. Accent: `blue`, `blue-bright`, `purple`.

## Honesty rule

This is a solo operation. **Do not add fake testimonials, customer logos, team headshots, or fabricated social-proof metrics.** If a piece of social proof becomes real later, add it with attribution. Any placeholder for future content should be a clearly-marked TODO HTML comment.

## License

Proprietary. © 2026 StrakLabs.
