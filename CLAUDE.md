# CLAUDE.md — MiroFish

## Project Overview
MiroFish is a multi-agent marketing campaign audience simulation engine. Users upload market research documents, describe a campaign, and the system simulates consumer reactions using AI agents.

## Tech Stack
- **Frontend:** Vue 3 + Vite 7 + Vue Router + D3.js + Axios
- **Backend:** Python 3.11+ / Flask + OpenAI SDK + Zep Cloud + CAMEL-OASIS
- **Package management:** npm (frontend/root), uv (backend Python)

## Project Structure
```
├── backend/          # Flask API (Python, managed by uv)
│   ├── app/
│   │   ├── api/      # REST endpoints
│   │   ├── services/ # Core business logic (ontology, graph, simulation, report)
│   │   ├── models/   # Data models
│   │   ├── utils/    # LLM client, file parsing, logging
│   │   └── config.py
│   ├── scripts/      # Simulation execution scripts
│   └── run.py        # Entry point
├── frontend/         # Vue 3 SPA (Vite)
│   └── src/
│       ├── components/  # Step1-Step5 workflow + GraphPanel
│       ├── views/       # Home, Process, Report, Interaction
│       ├── api/         # API client
│       ├── store/       # State management
│       └── router/
├── static/           # Static assets (logo, images)
└── index.html        # Landing page
```

## Common Commands
```bash
npm run setup:all      # Install all dependencies (Node + Python)
npm run dev            # Start both frontend (port 3000) and backend (port 5001)
npm run backend        # Backend only
npm run frontend       # Frontend only
npm run build          # Build frontend for production
```

## Environment
Requires `.env` file (copy from `.env.example`):
- `LLM_API_KEY` / `LLM_BASE_URL` / `LLM_MODEL_NAME` — OpenAI-compatible LLM
- `ZEP_API_KEY` — Zep Cloud for knowledge graph
- Optional: `LLM_BOOST_*` for a separate boost LLM

## Key Dependencies
- [OASIS](https://github.com/camel-ai/oasis) (camel-oasis) — Multi-agent social simulation
- [Zep Cloud](https://www.getzep.com/) (zep-cloud) — Knowledge graph & entity memory
- Flask + flask-cors — Backend API framework
- PyMuPDF — PDF document parsing

## License
AGPL-3.0
