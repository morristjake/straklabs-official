# StrakLabs Site — QA Report

Date: 2026-05-14
Reviewer: QA subagent

## Executive Summary
- Status: **PASS WITH NOTES**
- 9 pages built: **yes** (10 with `/preview`, which carries `noindex`)
- Build errors: 0
- Critical issues: 0
- Warnings: 3 pre-launch TODOs (Stripe placeholders, Termly legal text, founder photo) + 1 asset mismatch (`og-image.png` referenced vs `og-image.svg` shipped)

## 1. Build

`npm run build` from `C:\Users\makou\straklabs-site-v2` ran cleanly.

- output mode: `static`
- 10 page(s) built in 2.36s (Vite client build: 18ms; types generated in 71ms)
- Pages emitted:
  - `/about/index.html`
  - `/how-it-works/index.html`
  - `/our-data/index.html`
  - `/preview/index.html` (internal, `noindex`)
  - `/pricing/index.html`
  - `/privacy/index.html`
  - `/refund/index.html`
  - `/solutions/index.html`
  - `/terms/index.html`
  - `/index.html`
- All 9 required public routes present. **Zero errors, zero warnings** in build output.

## 2. Internal Links

Every internal `/...` link resolves to a file in `src/pages/`. Every in-page `#anchor` resolves to an `id=` on the same page.

| Source link | Target | Status |
|---|---|---|
| `/` | `src/pages/index.astro` | OK |
| `/how-it-works` | `src/pages/how-it-works.astro` | OK |
| `/our-data` | `src/pages/our-data.astro` | OK |
| `/solutions` | `src/pages/solutions.astro` | OK |
| `/pricing`, `/pricing#products` | `src/pages/pricing.astro` (`#products` at line 154) | OK |
| `/about` | `src/pages/about.astro` | OK |
| `/terms` | `src/pages/terms.astro` | OK |
| `/privacy` | `src/pages/privacy.astro` | OK |
| `/refund` | `src/pages/refund.astro` | OK |
| `#main` (skip link) | `<main id="main">` in BaseLayout | OK |
| Pricing TOC `#products`, `#compare`, `#niches`, `#custom`, `#faq`, `#cta` | All defined as section ids | OK |
| Terms TOC `#acceptance` … `#contact` (11 anchors) | All `h2 id=` match | OK |
| Privacy TOC `#introduction` … `#contact` (11 anchors) | All `h2 id=` match | OK |
| Refund TOC `#guarantee` … `#contact` (7 anchors) | All `h2 id=` match | OK |

External / non-route links:
- `https://straklabs.com` — self-canonical reference in legal pages. OK.
- `https://fonts.googleapis.com`, `https://fonts.gstatic.com` — Inter font. OK.
- `mailto:jake@straklabs.com` — only this one email, used everywhere consistently. OK.
- Stripe — see section 3.

**Broken links: 0.**

## 3. Stripe Placeholders

All three placeholders present and unchanged in `src/lib/site.ts`:

- `src/lib/site.ts:22` — `sampler: 'https://buy.stripe.com/REPLACE_SAMPLER_LINK'`
- `src/lib/site.ts:23` — `standard: 'https://buy.stripe.com/REPLACE_STANDARD_LINK'`
- `src/lib/site.ts:24` — `premium: 'https://buy.stripe.com/REPLACE_PREMIUM_LINK'`

A repo-wide grep for `buy.stripe.com` returned only those three lines. **No real Stripe URLs have leaked in.** Pricing tiers (`src/pages/pricing.astro:29,49,69`) and the preview page (`src/pages/preview.astro:102,111,121`) all reference these via the `STRIPE_LINKS` export — no hardcoded buy links anywhere.

**Action item before launch:** replace all 3 with real Stripe payment-link URLs.

## 4. Honesty Check

Grepped patterns: `testimonial`, `trusted by`, `loved by`, `customer says`, `5-star`, `our team`, `our employees`, `staff`, `team members`, `case study`, `featured in`, customer-count claims, awards, certifications.

- **Only match: `src/pages/index.astro:169`** — the allowed guard-rail comment: `<!-- DO NOT add customer testimonials here — solo operation, no fake social proof -->`. Allowed per spec.
- No fake testimonials, no fake stats, no fake awards, no fake company counts.
- "Our process / approach / standards" appear (e.g. our-data.astro, how-it-works.astro) — these are first-person plural about methodology, not claims about a team. The About page openly states "StrakLabs is a one-person operation" (`about.astro:44`).
- Sample CSV company names (`src/pages/our-data.astro:13–17`, `src/pages/preview.astro:28–29`) are the approved sourcing references — Crown Commercial PM, HC&M Commercial Properties, Gallaway Commercial, Meissner CRE, Pacific Coast Commercial. Contact names are `[REDACTED]`. Acceptable.
- Sole demo name **John Smith** at `src/components/DashboardPreview.astro:145` is explicitly captioned `Sample visualization — not a customer dashboard.` at line 156. Acceptable.
- Italicized pull-quotes on `/how-it-works` (`"Great for breadth. Weak for depth."` at line 115, `"Cheap upfront. Expensive in wasted sends."` at line 131, `"Built like a craft. Priced like a product."` at line 150) are unattributed editorial labels for the three columns. Not testimonials, but the italic + quote-mark styling could read like quotes; worth a sanity check by the human.
- Founder voice ("I read every email myself") is consistent with the solo-operator framing.

**Result: PASS.** No fake social proof anywhere.

## 5. SEO Meta

Every page calls `<BaseLayout>` with at minimum a `title`; all 9 public pages also supply a custom `description`. BaseLayout auto-generates canonical, OG, and Twitter Card tags. `noindex` is wired only on `/preview` (`preview.astro:38`) — correct.

| Page | title prop | description |
|---|---|---|
| `index.astro` | "StrakLabs — Hand-Verified B2B Leads" | custom |
| `how-it-works.astro` | "How It Works — StrakLabs" | custom |
| `our-data.astro` | "Our Data — StrakLabs" | custom |
| `solutions.astro` | "Solutions — StrakLabs" | custom |
| `pricing.astro` | "Pricing — StrakLabs" | custom |
| `about.astro` | "About StrakLabs" | custom |
| `terms.astro` | "Terms of Use" | custom |
| `privacy.astro` | "Privacy Policy" | custom |
| `refund.astro` | "Refund Policy" | custom |
| `preview.astro` | "Component Preview" | "Internal preview" + `noindex` |

All public pages have title + description. PASS.

**Asset note:** `BaseLayout.astro:18` references `/og-image.png` as default OG image, but `public/` ships only `og-image.svg`. Social platforms generally do not render SVG OG images. Either rename the file to `og-image.png` (after exporting), or update the default in `BaseLayout.astro` to `/og-image.svg`. See Recommended fix #5.

## 6. Mobile Responsiveness

Static analysis only (no browser). Patterns checked: Tailwind responsive prefixes on grids, paired display-text scaling, table overflow.

| Page | Notes | Risk |
|---|---|---|
| `index.astro` | Hero `grid-cols-1 lg:grid-cols-2`; FeatureGrid columns=5 → `grid-cols-1 sm:grid-cols-2 lg:grid-cols-5`; 3-step grid `md:grid-cols-3`; display text uses `text-display-sm md:text-display`. Trust-badges are `flex-wrap`. | None |
| `how-it-works.astro` | 3-column comparison stacks at `md:grid-cols-3`. `ProcessTimeline` is a vertical `<ol>` — naturally mobile-friendly. | None |
| `our-data.astro` | FeatureGrid columns=4 → mobile single col. StatCards `grid-cols-2 lg:grid-cols-4`. CSV table wrapped in `overflow-x-auto` (`CSVPreview.astro:27`). | None |
| `solutions.astro` | Use-case rows `grid-cols-1 lg:grid-cols-2` with explicit `order-1 / lg:order-2` for alternation. Illustration block uses `aspect-[5/4]`. | None |
| `pricing.astro` | Tiers `grid-cols-1 lg:grid-cols-3`. Comparison table inside `<div class="overflow-x-auto">` with `min-w-[680px]` and a mobile-only "Scroll horizontally" hint at `pricing.astro:209`. Coming-soon grid `md:grid-cols-2`. | None |
| `about.astro` | Founder block `grid-cols-1 lg:grid-cols-[280px_1fr]`. Contact cards `md:grid-cols-3`. | None |
| `terms.astro` / `privacy.astro` / `refund.astro` | Long-form prose inside `max-w-prose mx-auto`. TOC in a single card. Naturally fluid. | None |

`Nav.astro` provides a dedicated mobile drawer with `aria-expanded` toggling (`Nav.astro:43–60, 92–108`). No fixed-width layouts found.

**Result: PASS** — no obvious responsive risks.

## 7. Accessibility

- **`<img>` tags missing `alt`**: 0 — there are no `<img>` tags in `src/` at all. Imagery is emoji (`aria-hidden="true"`) or inline SVG (`aria-hidden="true"`). No alt violations possible.
- **Skip-to-content link**: present at `src/layouts/BaseLayout.astro:64`. Target `<main id="main">` at line 66. Styles defined in `src/styles/global.css:58, 70`. PASS.
- **Icon-only buttons with `aria-label`**: mobile-menu toggle (`Nav.astro:46`) carries `aria-label="Open menu"` / `"Close menu"` and `aria-expanded`. `AccordionFAQ` summary uses real text for the question; the +/× icon is decorative. PASS.
- **Heading hierarchy**: every page has exactly **one `<h1>`**, then `<h2>` (via SectionHeading) and `<h3>` (cards / FAQ). PASS.
- **Forms**: none on the site — all CTAs are `mailto:` or Stripe links. N/A.
- **Color contrast**: not verifiable statically. Lowest-contrast pairing in the system is `text-ink-3` on `bg-bg-2` (e.g. footer copyright, captions). Worth a Lighthouse pass once live.
- **Focus styles**: Tailwind defaults retained on links and buttons; `Button.astro` does not strip outline. OK.

## 8. Component Inventory

15 components in `src/components/`. Every component is imported somewhere; `Button` and `Card` get the heaviest reuse.

| Component | Imported by |
|---|---|
| `Nav.astro` | BaseLayout |
| `Footer.astro` | BaseLayout |
| `Button.astro` | index, how-it-works, our-data, solutions, pricing, about, preview, PricingCard |
| `Card.astro` | index, how-it-works, our-data, pricing, about, preview |
| `EyebrowText.astro` | All 9 public pages + preview |
| `GradientText.astro` | index, how-it-works, solutions, pricing, about, preview |
| `StatCard.astro` | our-data, preview |
| `FeatureGrid.astro` | index, our-data, about, preview |
| `AccordionFAQ.astro` | pricing, preview |
| `PricingCard.astro` | pricing, preview |
| `DashboardPreview.astro` | index, preview |
| `CSVPreview.astro` | our-data, preview |
| `ProcessTimeline.astro` | how-it-works, preview |
| `Section.astro` | index, how-it-works, our-data, solutions, pricing, about |
| `SectionHeading.astro` | index, how-it-works, our-data, pricing, about |

**No unused components. No duplicates.**

## 9. Outstanding TODOs

### a) Founder photo (1 location)
- `src/pages/about.astro:58` — `<!-- TODO: Replace placeholder with real founder photo -->`. Current placeholder is a gradient block with a stylized `J`. Captioned "Jake — Founder, Long Beach, California".

### b) Legal text (29 locations — all marked `<!-- TODO: Replace with full legal text from Termly export -->`)
The current text reads as competent first-draft policy copy, but the comments indicate intent to swap for full Termly output before launch.
- `src/pages/terms.astro` — 11 occurrences (lines 28, 70, 88, 99, 111, 123, 135, 148, 159, 170, 180)
- `src/pages/privacy.astro` — 11 occurrences (lines 28, 64, 88, 103, 113, 130, 149, 171, 181, 191, 201)
- `src/pages/refund.astro` — 7 occurrences (lines 24, 63, 80, 95, 106, 116, 131)
- `Last updated: April 28, 2026` is hardcoded in all three; refresh when content lands.

### c) Stripe links (3 placeholders — see section 3)
`REPLACE_SAMPLER_LINK`, `REPLACE_STANDARD_LINK`, `REPLACE_PREMIUM_LINK` in `src/lib/site.ts`.

## Final verdict

**PASS WITH NOTES.** The site builds cleanly, every link resolves, no fake social proof has slipped in, SEO and a11y fundamentals are in place, and responsive patterns look healthy. Launch blockers are exclusively pre-launch content swaps the codebase already flags as TODO: real Stripe links, real founder photo, and the final Termly legal text. One small asset mismatch (`og-image.png` vs `og-image.svg`) is worth fixing before social-share testing.

---

## Recommended fixes

1. **(BLOCKER) Replace the 3 Stripe placeholders** in `src/lib/site.ts:22–24` with real `https://buy.stripe.com/...` payment links for Sampler / Standard / Premium. Until this is done, every "Buy" button points to a dead URL.
2. **(BLOCKER) Paste the final Termly export** into `src/pages/terms.astro`, `src/pages/privacy.astro`, and `src/pages/refund.astro` (29 TODO markers total). Remove the TODO comments after replacement. Update each `lastUpdated` date.
3. **(SHOULD) Replace founder photo placeholder** at `src/pages/about.astro:53–58` with a real photo of Jake. Use `<img src="/jake.jpg" alt="Jake, founder of StrakLabs" />` (and drop the file into `public/`).
4. **(SHOULD) Reformat the three competitor pull-quotes** on `/how-it-works` (`how-it-works.astro:115, 131, 150`). Either drop the italics + quote marks, or relabel as "Our take" so they cannot be misread as customer testimonials.
5. **(SHOULD) Fix the OG image mismatch.** `BaseLayout.astro:18` defaults to `/og-image.png` but `public/` ships `og-image.svg`. Either (a) export a real PNG (1200×630 recommended) and drop it at `public/og-image.png`, or (b) change the default in `BaseLayout.astro` to `/og-image.svg`. Most social platforms don't render SVG OG images, so option (a) is preferred.
6. **(NICE) Run Lighthouse / axe** post-deploy. Pay attention to color contrast on any `text-ink-3` regions and run a 360px / 390px / 768px / 1024px viewport smoke test.
7. **(NICE) Consider adding `rel="noopener"` (and possibly `target="_blank"`)** on the Stripe links once real, so the checkout opens in a new tab and the marketing site keeps state. Currently `Button.astro` already supports `target` and `rel` props but neither is set on the pricing CTAs.
