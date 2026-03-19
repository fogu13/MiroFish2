# CLAUDE.md — Campaign Simulation Waitlist Website

## Project Overview

Build a landing page + waitlist site for a pre-launch B2B SaaS product: an **AI-powered campaign simulation engine** that lets marketers predict how their campaigns will land across different customer segments *before* spending budget.

The core concept: feed in a campaign idea and your customer context → get back a detailed prediction report showing segment-specific reactions, conversion likelihood, unintended consequences, and strategic recommendations. Think "simulated focus group in 60 seconds."

This is a **validation-stage product** — no live tool exists yet. The site's job is to:
1. Communicate the concept compellingly
2. Show a realistic example output (static, not live)
3. Collect email signups from interested marketers
4. Feel credible enough that a CMO at an SMB would trust it

The target user is a marketer or marketing manager at an SMB or mid-market company (10–500 employees), running email campaigns, probably using Klaviyo, HubSpot, Mailchimp or ActiveCampaign. They are smart, sceptical of hype, and allergic to vague AI promises. Speak to them like a peer, not a product.

---

## Product Name & Positioning

**Product name**: Use a placeholder name **"SimSend"** (or propose something better — you have creative latitude here).

**Tagline options** (pick the sharpest or write a better one):
- "Know how your campaign lands before you send it."
- "Simulate your campaign. Fix it before it costs you."
- "Your campaign, pressure-tested against every segment."

**Tone**: Confident, direct, slightly editorial. Not corporate. Not startup-hype. Think: a smart consultant who has seen too many failed campaigns and built a tool to fix that. European sensibility — understated intelligence over loud claims.

**Key differentiators to communicate:**
- Simulates real human segment reactions, not generic AI advice
- Works from *your* customer data and campaign context
- Surfaces risks and unintended consequences, not just "here's what will work"
- Private and secure — customer data never leaves your environment (important for EU/GDPR audience)
- Built on multi-agent simulation (briefly, without being technical)

---

## Site Structure

Build a **single-page site** with the following sections, in order:

### 1. Hero
- Bold headline + subheadline communicating the core value proposition
- A single primary CTA: "Join the waitlist" (scrolls to signup form or opens inline form)
- Optional secondary CTA: "See an example report ↓" (scrolls to the demo section)
- Background: atmospheric, not generic. Could be a subtle animated simulation effect, a dark grid, noise texture, or something that evokes "intelligence running in the background." Avoid stock-photo vibes entirely.

### 2. Problem Statement
- 2–3 punchy statements about the pain: campaigns that miss, budget wasted, unintended consequences not caught until it's too late
- Real examples are more convincing than abstract claims. Lean into specificity.
- Could be formatted as a short "before/after" or a list of familiar frustrations marketers recognise

### 3. How It Works
- 3-step flow, clean and simple:
  1. **Describe your campaign** — paste your brief, campaign idea, or connect your tools
  2. **We simulate the reactions** — multi-agent AI models your customer segments, predicts responses, surfaces objections
  3. **Get your prediction report** — segment-by-segment analysis, conversion likelihood, risks, strategic recommendations
- Keep technical detail minimal. Emphasise speed and actionability.

### 4. Example Report (the most important section)
- Show a **realistic-looking static mockup** of a prediction report output
- Use the KPN "Switch & Play" campaign as the example (real campaign, real output quality — this is what you ran through MiroFish)
- The report mockup should feel like a real document: structured, data-rich, credible
- Include (as a styled mockup, not real interactive UI):
  - Report title: *"Campaign Effectiveness Prediction: Segment Reactions & Strategic Insights"*
  - A brief summary callout (e.g. "Strong conversion predicted among gaming-affinity 18–34s. Risk: premium segment perception dilution.")
  - One segment breakdown card: Gaming-Affinity Young Adults — conversion prediction, key drivers, a simulated persona quote
  - One risk callout card: Premium Customer Perception Risk — with the simulated long-term subscriber quote
  - One Strategic Recommendations section with 3–4 bullet points
  - A label/badge: "Example output — generated from a real telecom campaign brief"
- This section should feel like the product "showing off." It's your proof of concept.

### 5. Use Cases / Who It's For
- Short section, 3–4 tiles or cards
- Cover: Campaign testing, VoC simulation (what do my customers really think?), pricing change impact, churn risk messaging
- Each card: icon + title + one-sentence description. No fluff.

### 6. Privacy / Data Promise
- Brief, specific, trustworthy — not legalese
- Key points to hit:
  - Your campaign data is used only to run your simulation — never stored or sold
  - GDPR-compliant by design, EU-based processing
  - Built for marketers who handle sensitive customer information
- This section should feel earnest, not like a checkbox. EU marketers will look for this.

### 7. Waitlist Signup
- Clean, minimal form: **Email address** + **Company name** (optional) + Submit button
- Below the form: a note like "No spam. No sales calls. We'll reach out when we're ready to show you something real."
- After submit: show a simple inline confirmation — "You're on the list. We'll be in touch."
- The form does **not** need to connect to a real backend — use a static confirmation on submit, or wire to a free Netlify Forms / Formspree endpoint if easy
- Optionally: a short one-line question below the email field: "What would you most want to simulate?" (free text, optional) — this is research gold for product discovery

### 8. Footer
- Logo / product name
- "Built on MiroFish (AGPL-3.0)" with link to https://github.com/666ghj/MiroFish — this is a license compliance requirement, not optional
- A note: "This is a pre-launch validation project. The product is in active development."
- No fake social proof, no fake team bios, no inflated claims

---

## Design Direction

**Aesthetic**: Refined dark-mode editorial. Think intelligence, precision, and quiet confidence. Not cyberpunk, not "AI startup purple gradient." More like a high-end B2B analytics tool crossed with a sharp European design studio.

**Specific direction:**
- **Background**: Very dark (near-black, not pure black — e.g. `#0d0d0f` or similar) with subtle texture or noise overlay. Sections can shift slightly in tone/depth.
- **Accent color**: A single precise accent — consider a warm amber (`#e8a020`) or electric teal (`#00c4a0`) or icy blue (`#4fc3f7`). Pick one and commit. Use it sparingly for CTAs, highlights, and data callouts in the report mockup.
- **Typography**: 
  - Display/headline: something with character — consider `Playfair Display`, `DM Serif Display`, `Fraunces`, or `Syne` for headlines. Load from Google Fonts.
  - Body: clean and readable — `DM Sans`, `Outfit`, or `Plus Jakarta Sans`. Not Inter, not Roboto.
  - Mono for data/report elements: `JetBrains Mono` or `IBM Plex Mono` — used in the report mockup to give a data-terminal feel
- **Layout**: Generous spacing. Not cramped. Let ideas breathe. The report section can be denser — that's intentional contrast.
- **Animations**: Subtle. A slow fade-in on scroll for sections. Perhaps a very subtle animated background in the hero (CSS only — e.g. slow-moving gradient or particle-like dots). The report mockup cards could animate in with a stagger. Nothing that slows the page or feels gimmicky.
- **Report mockup styling**: The report should look like a real product UI — dark card backgrounds, a left border accent colour on risk callouts, subtle grid lines, persona quotes in a blockquote style with monospace font, percentage figures in large type with the accent colour.

**Do NOT use:**
- Purple gradients
- Generic hero illustrations or stock imagery
- Blob shapes
- Rounded-everything "SaaS look"
- Fake testimonials or logos
- Any copy that says "revolutionary," "game-changing," or "unlock"

---

## Technical Requirements

- **Single HTML file** — no build system required. All CSS and JS inline or in `<style>`/`<script>` tags.
- **No frameworks** — vanilla HTML/CSS/JS only. Must be hostable on GitHub Pages or Netlify Drop with zero configuration.
- **Google Fonts** — load via `<link>` tag in `<head>`. Choose fonts that match the aesthetic direction above.
- **Responsive** — must look good on mobile (375px), tablet (768px), and desktop (1280px+). The report mockup section can scroll horizontally on mobile if needed.
- **Form handling** — on submit, either:
  - Show an inline "You're on the list" confirmation (JS, no backend needed), OR
  - Wire to Formspree (https://formspree.io) — use endpoint `https://formspree.io/f/REPLACE_WITH_ENDPOINT` as a placeholder with a comment in the code
- **Performance** — no heavy dependencies. Page should load fast. All animations CSS-only where possible.
- **Accessibility** — semantic HTML, proper heading hierarchy, sufficient colour contrast, keyboard-navigable form.

---

## Content Notes

### What to say about the technology (briefly, in an FAQ or How It Works section)
"SimSend uses multi-agent AI simulation — thousands of synthetic customer personas, each with their own motivations, objections, and decision logic — to model how real segments respond to your campaign. It's not a chatbot giving you generic advice. It's a simulation running your campaign through a digital representation of your audience."

Keep it to 2–3 sentences max anywhere it appears. Don't over-explain.

### What NOT to claim
- Do not claim the percentage predictions are statistically validated (they are not — they are simulation outputs)
- Do not claim real customer data is used in the demo (it is not — the example uses a reconstructed campaign brief)
- Do not imply the product is live or ready to use
- Do not use the word "accurate" to describe predictions — use "directional" or "indicative" instead

### GDPR / legal
- No cookie banners needed for a static site with no tracking
- If you add any analytics (optional), use a privacy-first option like Plausible or Fathom and note it in a comment — do NOT add Google Analytics
- The Formspree form will collect email addresses — add a single line below the form: "By signing up, you agree to receive occasional updates about SimSend. Unsubscribe anytime."

---

## File Output

Produce a single file: `index.html`

The file should be complete, self-contained, and ready to drag into Netlify Drop or push to a GitHub Pages repo.

Add clear HTML comments throughout marking each section (`<!-- HERO -->`, `<!-- HOW IT WORKS -->`, etc.) so it's easy to edit later.

At the top of the file, add a comment block:
```
<!--
  SimSend Landing Page
  Pre-launch waitlist site for AI campaign simulation tool
  Built with: Vanilla HTML/CSS/JS
  License compliance: Built on MiroFish (AGPL-3.0) — https://github.com/666ghj/MiroFish
  To deploy: drag index.html to netlify.com/drop OR push to GitHub Pages
  Form endpoint: replace REPLACE_WITH_ENDPOINT in Formspree URL with your actual endpoint
-->
```

---

## Final Check Before Delivering

Before finishing, verify:
- [ ] All 8 sections are present and in order
- [ ] The report mockup looks like a real product UI, not a wireframe
- [ ] The form shows a confirmation on submit (no broken form)
- [ ] The MiroFish AGPL attribution is in the footer with a link
- [ ] No fake testimonials, fake logos, or inflated claims anywhere
- [ ] Mobile layout works (check with a 375px viewport simulation in CSS)
- [ ] The accent colour is used consistently and sparingly
- [ ] Typography choices are loaded from Google Fonts and applied
- [ ] The tone throughout is confident and direct — not corporate, not hype
