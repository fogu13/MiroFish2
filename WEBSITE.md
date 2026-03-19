# SimSend Landing Page

Pre-launch waitlist site for **SimSend** — an AI-powered campaign simulation engine built on [MiroFish](https://github.com/666ghj/MiroFish) (AGPL-3.0).

SimSend lets marketers predict how their campaigns will land across customer segments *before* spending budget. Feed in a campaign idea and customer context, get back a prediction report with segment-specific reactions, conversion likelihood, risks, and strategic recommendations.

## Quick Start

Drag `index.html` into [Netlify Drop](https://app.netlify.com/drop) or push to GitHub Pages. No build step required.

For the full interactive demo (real MiroFish tool embedded via iframe), you also need the MiroFish backend and frontend running — see [Interactive Demo Setup](#interactive-demo-setup) below.

## What's in the Site

Single-page landing site with 8 sections:

1. **Hero** — headline, waitlist CTA, demo CTA
2. **Problem Statement** — 3 pain points marketers recognise
3. **How It Works** — 3-step flow (describe → simulate → report)
4. **Try It** — tabbed section with two modes:
   - **Guided Demo** — shows the real MiroFish tool running via iframe (falls back to a terminal-style walkthrough if backend is offline)
   - **Run Your Own** — email-gated form where visitors submit their own campaign brief and watch a real simulation run through the MiroFish UI
5. **Example Report** — static mockup of a prediction report (KPN "Switch & Play" telecom campaign)
6. **Use Cases** — campaign testing, VoC simulation, pricing impact, churn risk
7. **Privacy** — GDPR, data handling, EU processing
8. **Waitlist Signup** — email + optional company + optional free-text question
9. **Footer** — MiroFish AGPL-3.0 attribution

## Configuration

Edit the top of the `<script>` block in `index.html`:

```javascript
var MIROFISH_API = 'https://api.simsend.io';     // Your deployed MiroFish backend URL
var MIROFISH_FRONTEND = 'http://localhost:3000';  // Your deployed MiroFish Vue frontend URL
var REAL_SIMULATION_ENABLED = true;               // Set false to hide "Run Your Own" tab
```

### Form Endpoint

Replace `REPLACE_WITH_ENDPOINT` in the Formspree form action with your [Formspree](https://formspree.io) endpoint ID, or leave it as-is for a static confirmation without data collection.

## Interactive Demo Setup

The landing page can embed the real MiroFish tool in an iframe overlay. This requires:

### 1. MiroFish Backend

```bash
cd backend
pip install -r requirements.txt
# Configure .env with your API keys:
#   LLM_API_KEY=your-key
#   LLM_BASE_URL=https://api.openai.com/v1
#   LLM_MODEL_NAME=gpt-4o-mini          # Use mini for cheap demo runs
#   ZEP_API_KEY=your-zep-key
python run.py
```

Backend runs on `http://localhost:5001`. CORS is pre-configured to allow all origins.

### 2. MiroFish Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:3000`.

### 3. Demo API Endpoints

The backend includes a `/api/demo` blueprint with:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/demo/simulate` | POST | Start a constrained simulation from `{ brief, email }` |
| `/api/demo/status/<task_id>` | GET | Poll progress (step, progress, resource IDs) |
| `/api/demo/result/<task_id>` | GET | Get final report markdown |
| `/api/demo/guided` | GET | Get cached KPN demo resource IDs |
| `/api/demo/guided/start` | POST | Start a fresh KPN guided demo pipeline |

**Rate limits:** 1 simulation per email per 24h, 50 global per day.

**Constrained settings:** `max_rounds=3`, single platform (Reddit), uses whatever model is configured in `.env`.

### 4. Embed Mode

All MiroFish frontend views support `?embed=true` query parameter, which hides the navigation header for a cleaner iframe experience. The landing page appends this automatically.

### 5. Warm the Guided Demo Cache

After the backend is running, call:

```bash
curl -X POST http://localhost:5001/api/demo/guided/start
```

This pre-runs the KPN campaign simulation so the guided demo loads instantly for visitors. Takes 2-3 minutes to complete.

## Design

- **Background:** Near-black `#0d0d0f` with subtle noise texture
- **Accent:** Warm amber `#e8a020`
- **Fonts:** Fraunces (headlines), DM Sans (body), JetBrains Mono (data/code) — loaded from Google Fonts
- **Tone:** Confident, direct, slightly editorial. Not corporate, not startup-hype.

## Tech Stack

- Vanilla HTML/CSS/JS (no build system, no frameworks)
- Google Fonts via `<link>` tag
- CSS-only animations with `prefers-reduced-motion` support
- IntersectionObserver for scroll-triggered fade-ins
- Formspree for form handling (optional)

## Files

| File | Purpose |
|------|---------|
| `index.html` | The complete landing page (single file, self-contained) |
| `kpn_campaign_brief.md` | KPN "Switch & Play" campaign brief — source data for the example report and guided demo |
| `kpn_market_research.md` | KPN market research — additional context for realistic simulation output |
| `websiteinstructions.md` | Original design brief used to build the site |
| `backend/app/api/demo.py` | Demo API endpoints for the landing page |

## License

The landing page itself is part of this project. MiroFish is licensed under AGPL-3.0 — see the [MiroFish repository](https://github.com/666ghj/MiroFish) for details. Attribution is included in the site footer as required.
