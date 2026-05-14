# StrakLabs Website Build Specification

This file is the complete build spec for the StrakLabs marketing
website. Claude Code references this file when executing the build
goal. Do not modify this file mid-build.

---

## Project Context

**Business:** StrakLabs (straklabs.com) is a one-person B2B lead
list business based in Long Beach, California. Operator: Jake.
Sells hand-verified contact lists in narrow niches as one-time CSV
purchases via Stripe payment links. No SaaS, no subscriptions,
no client calls.

**Tiers:**
- Sampler — $47 (~30 verified contacts)
- Standard — $297 (~150 fully complete contacts)
- Premium — $497 (~500 contacts, tiered)

**First niche live:** California Commercial Property Managers
**Coming niches:** Insurance agents, med spas, commercial GCs,
dental/vet practice owners

**Buyers:** Lead-gen agencies, B2B sales teams, solar installers,
commercial HVAC/roofing contractors, recruiters, indie founders.

**Critical:** This is a solo operation. Founder-led. Jake is the
only person. Do NOT create fake team members, testimonials, logos,
or fabricated social proof anywhere.

---

## Tech Stack (Non-Negotiable)

- **Framework:** Astro v4+ with TypeScript
- **Styling:** Tailwind CSS via @astrojs/tailwind
- **Components:** Astro components (.astro)
- **Icons:** Inline SVG or astro-icon
- **Fonts:** Inter from Google Fonts (400/500/600/700)
- **Deploy target:** Cloudflare Pages
- **Output:** Static HTML/CSS/JS

Do not use Next.js, Gatsby, React, or Vue unless strictly required
for interactivity.

---

## Design System

Dark theme matching the reference aesthetic.

### CSS Variables (define in tailwind.config.mjs and global.css)

```
--bg:          #08080F
--bg-2:        #0E0E1A
--bg-3:        #141424
--ink:         #EEEEF8
--ink-2:       #9898B8
--ink-3:       #55556A
--blue:        #6366F1
--blue-bright: #818CF8
--blue-glow:   rgba(99, 102, 241, 0.35)
--purple:      #8B5CF6
--green:       #10B981
--amber:       #F59E0B
--red:         #EF4444
--rule:        rgba(255,255,255,0.08)
--rule-2:      rgba(255,255,255,0.04)
```

### Gradients
- Primary CTA: `linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%)`
- Hero accent: `linear-gradient(135deg, #6366F1 0%, #A78BFA 100%)`
- Soft glow: radial at 50% 0%, --blue-glow → transparent

### Typography (Inter)
- Display (h1): 56px desktop / 36px mobile, 700, tracking -0.04em
- H2: 40px / 28px, 700, tracking -0.03em
- H3: 24px / 20px, 600, tracking -0.02em
- Body: 17px / 16px, 400, line-height 1.65
- Small: 14px, 500
- Eyebrow: 12px uppercase, tracking 0.12em, 600, --blue

### Layout
- Max content width: 1200px
- Section padding: 96px vertical desktop / 64px mobile
- Card border-radius: 12px
- Button border-radius: 8px

### Buttons
- **Primary:** gradient bg, white text, subtle shadow, lift on hover
- **Secondary:** transparent + --rule border, --ink text, --bg-2 on hover
- **Ghost:** no border, --ink-2 text, --ink on hover
- Sizes: sm (32px), md (40px), lg (48px)

### Cards
- Background: --bg-2
- Border: 1px solid --rule
- Padding: 32px desktop / 24px mobile

### Animation Rules
- Subtle only. No bouncing, no parallax, no aggressive scroll effects.
- Fade-in on scroll for sections (intersection observer, 600ms)
- Smooth scroll for anchor links
- Button hovers: 150ms ease
- Card hovers: 200ms ease

---

## Site Structure — 9 Pages

```
/             Home
/how-it-works How we build lists
/our-data     Data quality + sources
/solutions    Use cases by buyer type
/pricing      Full pricing with comparison + FAQ
/about        Founder story + methodology
/terms        Terms of Use
/privacy      Privacy Policy
/refund       Refund Policy
```

### Navigation (sticky top, all pages)
- **Left:** StrakLabs logo (text wordmark, weight 700)
- **Center:** How It Works | Our Data | Solutions | Pricing | About
- **Right:** "Get Started" primary button → /pricing#products
- **Mobile:** hamburger menu

### Footer (all pages)
- Column 1: StrakLabs logo + tagline + © 2026
- Column 2: Product (How It Works, Our Data, Pricing)
- Column 3: Company (About, Resources placeholder)
- Column 4: Legal (Terms, Privacy, Refund Policy)
- Bottom: "Made in Long Beach, CA" + jake@straklabs.com

---

## Page 1: Home (/)

### Section A — Hero (split layout)

**Left content:**
- Eyebrow: "B2B LEADS THAT DRIVE REVENUE"
- Headline (two lines, second line has gradient):
  - "Hand-Verified B2B Leads."
  - "Delivered. Close More Deals." (gradient)
- Subhead: "StrakLabs delivers accurate, verified, intent-rich B2B
  leads so your sales team can focus on what matters — closing deals."
- CTAs: Primary "Get Started →" / Secondary "View Pricing"
- Three trust badges:
  - 🛡 100% Verified — Accurate & Reliable
  - 🔒 Privacy Compliant — CCPA & CAN-SPAM
  - ⚡ Fast Delivery — Lists in 24–48 hours

**Right side — Dashboard preview mockup:**
Build a faux product dashboard (SVG or HTML/CSS card) showing:
- Mini sidebar: Dashboard, Leads, Campaigns, Downloads, Integrations, Settings
- Top stats row: Total Leads 25,430 | Delivered 24,812 | Open Rate 42.7% | Response Rate 7.3% (each with green +% delta)
- Line chart: "Leads Delivered" with 7 data points trending up
- Donut chart: "Top Industries" — SaaS, Tech, Healthcare, Finance, Ecommerce, Other
- Recent leads mini-table: 1 row — John Smith, VP Sales, Acme Inc., SaaS, New York NY
- Caption below: "Sample visualization — not a customer dashboard."

Background: very subtle radial glow at top-center using --blue-glow.

### Section B — Value Prop Strip (5-column)

Heading (centered): "Leads That Drive Real Results"
Sub: "We don't just sell leads. We deliver opportunities."

Five columns:
- 🎯 **Highly Targeted** — Filter by industry, title, location, company size, revenue, and more.
- ✓ **100% Verified** — Every lead is manually verified for accuracy and deliverability.
- 📊 **Intent-Rich Data** — Engage prospects actively searching for solutions like yours.
- 🛡 **Fresh & Compliant** — We follow strict data compliance standards you can trust.
- 🎧 **Dedicated Support** — Real humans. Real fast. We're here to help you succeed.

### Section C — Two-Panel Feature (cards side by side)

**Left Card — "Fuel Your Sales Engine":**
Sub: "Whether you need a one-time list or a steady flow of leads, we have a solution for your business."
- 🎯 **One-Time Lists** — Perfect for specific campaigns and quick wins.
- 📋 **Subscriptions** — Consistent pipeline. Predictable growth.
- 🔍 **Custom Solutions** — Tailored lead lists built for your ideal customer profile.

CTA: "Explore Solutions →" → /solutions

**Right Card — "Our Guarantee":**
- ✓ Accurate & Verified Leads
- ✓ On-Time Delivery
- ✓ Data Compliance Guaranteed
- ✓ 100% Satisfaction or Your Money Back

Founder note (styled blockquote):
> "Every list ships with a bounce-rate guarantee. If more than 5% of emails fail to deliver, you get replacements or a refund. No forms, no friction."
> — Jake, Founder

**Do not include a customer testimonial here.**

### Section D — How It Works Preview (3 steps)

Heading: "From Request to Revenue in 3 Steps"
- **Step 1:** 🎯 **Define Your ICP** — Industry, geography, titles, and company size — tell us exactly who you want to reach.
- **Step 2:** 🔍 **We Build & Verify** — We source, enrich, and verify every contact by hand. No stale databases, no recycled data.
- **Step 3:** 📥 **Delivered to Your Inbox** — Get a clean CSV ready to import into your outreach tool of choice.

CTA: "See the full process →" → /how-it-works

### Section E — Final CTA Strip

Heading (centered): "Ready to Build a Bigger Pipeline?"
Sub: "Get high-quality B2B leads delivered to your inbox."
Button: "Get Started Today →" → /pricing#products

---

## Page 2: How It Works (/how-it-works)

### Hero
- Eyebrow: "OUR PROCESS"
- Headline: "How We Build Lists Others Can't"
- Sub: "Most data providers sell you the same recycled database. We hand-source every contact from scratch — for every list, every time."

### Process — 5 Stages (vertical timeline, alternating bg)

**Stage 1: SOURCE**
"We start where the big databases stop. For each niche, we pull from Google Maps, industry directories, license databases, association rosters, and public records — sources that haven't been picked over by every Apollo competitor."
Stat: "20+ sources cross-referenced per list"

**Stage 2: QUALIFY**
"Every company gets scored against the niche criteria. We visit websites, read about pages, and reject companies that don't fit. National chains, residential-only firms, dead businesses — all filtered out before they reach your list."
Stat: "60–70% of sourced companies get rejected"

**Stage 3: ENRICH**
"We hunt down the actual decision-maker. Owner, principal, operations director — whoever signs the checks. No 'info@' generic inboxes unless we can't find the person, and we flag those clearly."
Stat: "Named decision-maker on 85%+ of contacts"

**Stage 4: VERIFY**
"Every email gets validated through SMTP verification. We check MX records, mailbox existence, and catch-all status. Emails that fail get retried, then dropped if still bad."
Stat: "<5% bounce rate guaranteed"

**Stage 5: DELIVER**
"Clean CSV in your inbox within 60 seconds of purchase. Pre-formatted for Instantly, Smartlead, Apollo, or any outreach tool. First name and last name split. Ready to send."
Stat: "60-second delivery, fully automated"

### What Makes Us Different (3-column comparison)

Heading: "Why Our Lists Beat the Big Databases"

**Column 1 — Big databases (Apollo, ZoomInfo):**
- Built for enterprise SaaS sales at scale
- Generic data covering millions of contacts
- Thinnest in narrow regional verticals
- $1,000+/month minimum spend
- You do all the filtering yourself
- *Verdict: "Great for breadth. Weak for depth."*

**Column 2 — Cheap list brokers (Fiverr, Upwork):**
- Outsourced data entry from overseas
- Mostly recycled or scraped from old sources
- High bounce rates (10–30%+ typical)
- Quality varies wildly per seller
- Often violates platform ToS
- *Verdict: "Cheap upfront. Expensive in wasted sends."*

**Column 3 — StrakLabs (highlighted with --blue border):**
- Hand-built for one niche at a time
- Sources the big databases ignore
- <5% bounce guarantee
- Founder-verified, not outsourced
- Ready to use the moment it lands
- *Verdict: "Built like a craft. Priced like a product."*

CTA: "See the data →" → /our-data

---

## Page 3: Our Data (/our-data)

### Hero
- Eyebrow: "DATA QUALITY"
- Headline: "What's Actually in Every List"
- Sub: "Transparency over hype. Here's exactly what you get and how we get it."

### CSV Preview Section

Heading: "Sample Output Format"

Build a styled table with these columns and 5 sample rows (names redacted, real company names visible):

| Company | City | Contact | Title | Email Status | LinkedIn |
|---------|------|---------|-------|--------------|----------|
| Crown Commercial PM | Los Angeles | [REDACTED] | CEO | ✓ Verified | View Profile |
| HC&M Commercial Properties | San Francisco | [REDACTED] | President | ✓ Verified | View Profile |
| Gallaway Commercial | Sacramento | [REDACTED] | President | ✓ Verified | View Profile |
| Meissner CRE | San Diego | [REDACTED] | VP Business Dev | ✓ Verified | View Profile |
| Pacific Coast Commercial | San Diego | [REDACTED] | Director | ✓ Verified | View Profile |

Note: "Real CSV ships with names and email addresses unredacted. Phone numbers included where publicly available."

### Data Sources (4-column grid)

Heading: "Where Our Data Comes From"
Sub: "Public, ethically-sourced, compliance-ready."

- 🗺 **Verified Business Listings** — Google Maps, Yelp, and major business directories with manual verification.
- 📋 **Industry Association Rosters** — BOMA, IREM, CCIM, state licensing boards, and trade association directories.
- 🌐 **Company Websites** — Direct extraction from team pages, about pages, and contact pages.
- 🔍 **Public Records** — Business filings, license databases, and regulatory records.

Closing: "We do not scrape LinkedIn at scale. We do not buy recycled data. We do not enrich from breached databases."

### Compliance Section (3 cards)

Heading: "Compliance Built In"

- **CCPA:** "California Consumer Privacy Act compliant. Every contact subject to opt-out requests. We honor removal requests within 30 days."
- **CAN-SPAM:** "All contacts are business-use only. Recipients may unsubscribe from your campaigns per CAN-SPAM requirements — your responsibility as the sender."
- **GDPR:** "Lists are US-focused. We do not include EU contacts. If you need international data, contact us directly."

### Quality Metrics (4 stat cards)

Heading: "Quality, In Numbers"

- **<5%** Bounce rate guaranteed
- **85%+** Named decision-makers
- **30 days** Maximum data age before re-verification
- **100%** Hand-verified, never outsourced

Note: "These are the standards we hold ourselves to. If a list falls below these standards on your end, the guarantee triggers."

---

## Page 4: Solutions (/solutions)

### Hero
- Eyebrow: "SOLUTIONS BY USE CASE"
- Headline: "Built for the Way You Sell"
- Sub: "Whatever your go-to-market motion looks like, the right list makes it faster."

### Five Use Case Sections (alternating L/R layout)

**1. Cold Email Agencies**
"Your clients want pipeline. You need fresh, verified data that won't tank deliverability. StrakLabs ships lists tuned for outbound — split names, verified emails, low bounce rates, formatted for Instantly and Smartlead out of the box."
Best for: Lead-gen agencies, SDR-as-a-service teams
CTA: "See pricing →"

**2. In-House B2B Sales Teams**
"Skip the $1,000/month enterprise data tools. Buy lists for your specific ICP and territories. Pay once, own the data, no seats, no contracts."
Best for: Founders running their own outreach, small sales teams
CTA: "See pricing →"

**3. Recruiters & Headhunters**
"Niche-specific decision-maker lists for specialty roles. Useful for outreach, sourcing, and BD."
Best for: Boutique recruiters, executive search, technical sourcing
CTA: "See pricing →"

**4. Service Contractors**
"Solar installers, commercial HVAC, roofers, cleaning services — you need to reach property managers and facility directors. Our lists are built for exactly that."
Best for: Commercial services companies pursuing larger contracts
CTA: "See pricing →"

**5. Custom Builds**
"Need a niche we don't list yet? Tell us your ICP — industry, geography, titles, company size — and we'll build it. Custom lists start at $297 and ship in 5–7 days."
Best for: Anyone whose niche isn't in the standard catalog
CTA: "Request custom →" (mailto:jake@straklabs.com)

---

## Page 5: Pricing (/pricing)

### Hero
- Eyebrow: "PRICING"
- Headline: "Simple Pricing. Real Value."
- Sub: "One-time payment. CSV delivered in 60 seconds. No subscription required."

### Pricing Tiers (3 cards, middle highlighted "Most Popular")

**TIER 1 — SAMPLER ($47)**
- Badge: "Best for first-time buyers"
- Description: "Test the data quality before committing"
- Features:
  - ✓ ~30 verified contacts
  - ✓ Single niche
  - ✓ Named decision-makers
  - ✓ Verified emails (under 5% bounce)
  - ✓ Direct phone numbers where available
  - ✓ Instant CSV delivery
  - ✓ 7-day money-back guarantee
- CTA: "Buy Sampler — $47"
- Link: `https://buy.stripe.com/REPLACE_SAMPLER_LINK`

**TIER 2 — STANDARD ($297)** ← Featured
- Badge: "Best value" (gradient background)
- Description: "Our hero product. Most buyers start here."
- Features:
  - ✓ ~150 verified contacts
  - ✓ Single niche, full geographic coverage
  - ✓ Named decision-makers + titles
  - ✓ Verified emails + direct phones
  - ✓ LinkedIn URLs included
  - ✓ Pre-formatted for Instantly/Smartlead/Apollo
  - ✓ Instant CSV delivery
  - ✓ Bounce-rate guarantee
  - ✓ 7-day money-back guarantee
- CTA (gradient, prominent): "Buy Standard — $297"
- Link: `https://buy.stripe.com/REPLACE_STANDARD_LINK`

**TIER 3 — PREMIUM ($497)**
- Badge: "Best for agencies"
- Description: "Maximum coverage, maximum value per contact"
- Features:
  - ✓ ~500 contacts (tiered for transparency)
  - ✓ Named decision-makers + general inboxes + LinkedIn-only rows
  - ✓ Contact tier labels for filtering
  - ✓ Verified emails + direct phones
  - ✓ LinkedIn URLs for all rows
  - ✓ Instant CSV delivery
  - ✓ Bounce-rate guarantee
  - ✓ 7-day money-back guarantee
  - ✓ Priority email support
- CTA: "Buy Premium — $497"
- Link: `https://buy.stripe.com/REPLACE_PREMIUM_LINK`

### Comparison Table
Full feature matrix comparing all 3 tiers across: contact count, geographic coverage, named %, phone coverage, LinkedIn coverage, format optimization, delivery speed, support level, guarantee.

### Current Niches Section

Heading: "Available Niches"

**Active card:**
🏢 **California Commercial Property Managers — AVAILABLE**
"Decision-makers at commercial PM firms across LA, OC, SD, SF, Sacramento, and the Inland Empire. Perfect for solar installers, commercial HVAC, roofing, cleaning services."

**Coming soon cards (4):**
- 🏥 Med Spa Owners — Coming Soon
- 🛡 Independent Insurance Agents — Coming Soon
- 🏗 Commercial Construction GCs — Coming Soon
- 🦷 Independent Dental & Vet Practices — Coming Soon

Each has "Notify me when ready" mailto link.

### Custom Request CTA Strip
"Need a niche we don't have yet? Custom lists start at $297 and ship in 5–7 days."
CTA: "Request a custom list →"

### FAQ Section (accordion, 8 questions)

**Q1. How long until I get the list?**
A: Instant. As soon as Stripe confirms your payment, you'll receive a CSV download link by email — typically within 60 seconds.

**Q2. What format is the CSV?**
A: Standard CSV with columns: first_name, last_name, company_name, title, email, phone, city, state, linkedin_url, verification_status, contact_type. Imports directly into Instantly, Smartlead, Apollo, HubSpot, Salesforce, and Google Sheets.

**Q3. What happens if emails bounce?**
A: We guarantee under 5% hard-bounce rate. If you exceed it on your initial send, just forward us your bounce report and we'll either send replacement contacts or refund the difference. No forms, no hoops.

**Q4. Can I get a refund?**
A: Yes. 7-day money-back guarantee on every list, no questions asked. Just email jake@straklabs.com.

**Q5. Where does the data come from?**
A: Public business directories, industry association rosters, company websites, and public records. Cross-referenced from 20+ sources per list. Read our full process at /how-it-works.

**Q6. Can I resell the list?**
A: No. Lists are licensed for your own outreach only. Reselling, redistributing, or sharing with third parties violates our terms.

**Q7. Do you do custom lists?**
A: Yes. Custom builds start at $297 and ship in 5–7 days. Email jake@straklabs.com with your ICP and we'll send a quote.

**Q8. Is the data CCPA / CAN-SPAM / GDPR compliant?**
A: Our sourcing is fully compliant. As the sender, you're responsible for compliance in your outreach. We provide business contact data only — no personal consumer info. We don't include EU contacts.

---

## Page 6: About (/about) — FOUNDER-LED

### Hero
- Eyebrow: "ABOUT STRAKLABS"
- Headline: "Built by an Operator, for Operators"
- Sub: "StrakLabs is a one-person operation. That's not a weakness — it's the whole point."

### Founder Story (large two-column)

**Left:** Founder photo placeholder ("Jake — Founder" caption)

**Right:** Long-form story:
> "Hi, I'm Jake. I run StrakLabs from Long Beach, California.
>
> I started this after months of paying $1,000+/month for B2B data tools that returned half-stale leads in the niches I actually wanted to reach. The enterprise databases are built for enterprise SaaS prospecting — they're thin where I needed depth, and they charge enterprise prices either way.
>
> So I built a process. Source from places the big databases ignore. Verify every contact by hand. Ship clean CSVs in narrow niches at prices that make sense for small operators.
>
> Every list you buy from StrakLabs is built by me, personally. Not a team of overseas VAs. Not a recycled database with a new label on it. Just careful, deliberate work, one niche at a time.
>
> If you need a niche I don't have yet — email me. I read every email myself."
>
> — Jake
> jake@straklabs.com

### Why Solo Is a Feature (3-column)

Heading: "Why Single-Operator Means Better Data"

- 🎯 **Accountability** — "When the founder is the verifier, quality doesn't slip. Every list ships with my name on it."
- ⚡ **Speed** — "No team meetings, no approval chains. Custom builds ship in days, not weeks."
- 💰 **Pricing** — "No overhead means lower prices than teams of 20 selling the same thing for 10x more."

### Methodology Section
Heading: "How I Work"
Description: "Every list follows the same five-stage process: source, qualify, enrich, verify, deliver. Read the full methodology at /how-it-works."
CTA: "See the process →"

### Contact Block
- 📧 Email: jake@straklabs.com (most responsive)
- 📍 Based in: Long Beach, California
- 🕐 Response time: Within 24 hours, Mon–Fri

**Do not include phone unless real and monitored. Do not add fake office addresses or fake team members.**

---

## Pages 7-9: Legal (/terms, /privacy, /refund)

Simplified layout — same nav and footer but focused content layout (max-width 760px, clean typography).

If existing terms.html, privacy.html, refund.html exist in the project directory, port their content. Otherwise generate placeholder structures with `[CONTENT TO BE COPIED FROM TERMLY]` markers.

Each legal page must include:
- Last updated: April 28, 2026
- Contact: jake@straklabs.com, 3252 Senasac Ave, Long Beach, CA 90808
- Section headings with anchor links
- Same site footer

---

## Honesty Rules (NON-NEGOTIABLE)

**DO NOT INCLUDE:**
- ✗ Fake team members or fabricated bios
- ✗ Fake customer testimonials with made-up names
- ✗ Fake logo clouds ("Trusted by 2,000+ companies")
- ✗ Fabricated metrics or revenue claims
- ✗ Fake awards or certifications
- ✗ AI-generated photos of "team" or "customers"
- ✗ Phony case studies
- ✗ "Used by [Big Company]" claims without permission

**DO INCLUDE (real things only):**
- ✓ Founder photo placeholder (real photo added later)
- ✓ Real bounce-rate guarantee
- ✓ Real product features
- ✓ Real founder quotes (signed by Jake)
- ✓ Real contact information
- ✓ Honest comparison vs competitors
- ✓ Honest pricing
- ✓ Real founder story

For social proof we don't have yet, leave clearly-marked placeholders:
```
<!-- TODO: Customer testimonial — add after first 10 real customers -->
```

---

## Technical Requirements

### Project Setup
- Initialize Astro v4+ with TypeScript
- Add @astrojs/tailwind integration
- Configure tailwind.config.mjs with design tokens
- Set up src/layouts/BaseLayout.astro (shared shell)
- Set up src/components/ for reusable pieces:
  - Nav.astro, Footer.astro
  - Button.astro, Card.astro
  - EyebrowText.astro, GradientText.astro
  - StatCard.astro, FeatureGrid.astro
  - AccordionFAQ.astro (alpinejs or vanilla JS)
  - PricingCard.astro, DashboardPreview.astro
  - CSVPreview.astro, ProcessTimeline.astro

### Pages
- src/pages/index.astro, how-it-works.astro, our-data.astro, solutions.astro, pricing.astro, about.astro, terms.astro, privacy.astro, refund.astro

### Assets
- public/favicon.svg (simple "S" wordmark placeholder)
- public/og-image.png (placeholder 1200x630)
- src/assets/ for inline SVG icons

### SEO (every page)
- Unique `<title>`
- Meta description (<160 chars)
- Open Graph tags (og:title, og:description, og:image, og:url)
- Twitter Card tags
- Canonical URL tag

### Performance
- No JavaScript on pages without interactivity (Astro default)
- Inline critical CSS
- Lazy-load below-the-fold images
- Target Lighthouse score 95+ across all pages

### Accessibility
- Semantic HTML5 (nav, main, section, article, footer)
- ARIA labels on icon-only buttons
- Visible focus rings on all interactive elements
- WCAG AA color contrast
- Keyboard-accessible mobile menu
- Skip-to-content link in nav

### Responsive Breakpoints
- Mobile: 375px (test minimum)
- Tablet: 768px
- Desktop: 1280px
- Test every page at all three.

---

## Deployment

Create README.md at project root:

```
# StrakLabs Website

## Local development
npm install
npm run dev
→ http://localhost:4321

## Build
npm run build
→ output in /dist

## Deploy to Cloudflare Pages
1. Push to GitHub
2. Connect repo in Cloudflare Pages dashboard
3. Build command: npm run build
4. Build output: dist
5. Set environment variable NODE_VERSION=20

## Replace Stripe payment links
Search for REPLACE_SAMPLER_LINK, REPLACE_STANDARD_LINK,
REPLACE_PREMIUM_LINK across src/pages/ and replace with actual
Stripe URLs.

## Custom domain
Point straklabs.com via CNAME to <project>.pages.dev in
Cloudflare DNS.
```

---

## Execution Phases

Execute in order. After each phase, report progress: phase complete, files created, any blockers.

### Phase 1 — Foundation (handle directly, no subagents)
- Initialize Astro project with TypeScript and Tailwind
- Configure tailwind.config.mjs with full design tokens
- Build src/layouts/BaseLayout.astro with nav, footer, font loading
- Build Nav.astro and Footer.astro
- Build minimal index.astro showing "Hello StrakLabs" in BaseLayout
- Verify with npm run dev

### Phase 2 — Design Primitives (handle directly, no subagents)
- Build all shared components (Button, Card, EyebrowText, GradientText, StatCard, FeatureGrid, AccordionFAQ, PricingCard, DashboardPreview, CSVPreview, ProcessTimeline)
- Create /preview route rendering every component
- Test responsiveness on each

### Phase 3 — Marketing Pages (DELEGATE — 5 subagents in parallel)

Spawn 5 subagents simultaneously:
- subagent-home → /index.astro
- subagent-how-it-works → /how-it-works.astro
- subagent-our-data → /our-data.astro
- subagent-solutions → /solutions.astro
- subagent-pricing → /pricing.astro

Each subagent receives:
- Page-specific content spec from this document
- Access to shared components from Phase 2
- Instructions to use only defined design tokens
- Requirement for mobile responsiveness

When all complete, run npm run dev and visually verify each.

### Phase 4 — About Page (handle directly)
Build /about.astro yourself. Founder story is high-stakes — tone must be honest, direct, slightly understated. Don't oversell.

### Phase 5 — Legal Pages (delegate to 1 subagent)
Spawn subagent-legal to build /terms, /privacy, /refund using simplified legal layout. Port content from existing terms.html, privacy.html, refund.html if present; else use TODO markers.

### Phase 6 — QA Pass (delegate to 1 subagent)
Spawn subagent-qa:
- Visit every page in dev mode
- Verify all internal links work
- Verify all CTAs point to correct destinations
- Verify mobile responsiveness at 375px, 768px, 1280px
- Verify NO fake testimonials, logos, or team members
- Verify SEO meta tags on every page
- Verify WCAG AA contrast
- Run npm run build (must be zero errors)
- Generate qa-report.md at project root

### Phase 7 — Final Polish
- Address QA report issues
- Update README.md
- Print final summary:
  - All pages built (with paths)
  - All components built
  - All TODOs / placeholders requiring human action
  - Stripe link replacement instructions
  - Cloudflare deployment instructions

---

## When You're Stuck

- **Network failure:** retry with exponential backoff
- **Missing dependency:** install via npm
- **Ambiguous design:** pick the option closest to reference aesthetic
- **Content question:** refer to this document; if not answered, default to honest/conservative phrasing
- **Stripe links:** leave as REPLACE_* placeholders, never invent

Do not pause for clarification mid-build unless truly blocked. Document decisions in the QA report for review.

---

## Completion Conditions

You are done ONLY when ALL of these are true:
- ✓ `npm run build` completes with zero errors
- ✓ All 9 pages render correctly in dev mode
- ✓ Every page is mobile-responsive at 375/768/1280
- ✓ Every internal link works
- ✓ qa-report.md exists at project root
- ✓ README.md has deployment instructions
- ✓ No fake content anywhere (testimonials, logos, team)
- ✓ All Stripe buttons use REPLACE_* placeholders
- ✓ Final summary printed to terminal

Once met, signal completion and stop.
