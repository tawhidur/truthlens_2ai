# TruthLens AI

Multimedia authenticity verification platform. Upload images, audio, or video and receive evidence-based authenticity reports powered by forensic AI.

## Quick Start

### Run everything (recommended)

**Terminal 1 — Backend:**
```bash
bash scripts/start-backend.sh
```

**Terminal 2 — Frontend:**
```bash
bash scripts/start-frontend.sh
```

Or from the project root (requires `npm install` once):
```bash
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

### Docker

```bash
docker compose up --build
```

## Deployment

The app is platform-agnostic; Docker Compose is the reference path.

1. **Configure secrets.** Copy `.env.example` to `.env` at the project root and set real values — especially `ADMIN_PASSWORD`, `JWT_SECRET`, your domain in `NEXT_PUBLIC_SITE_URL` / `NEXT_PUBLIC_API_URL` / `PUBLIC_API_URL`, and `CORS_ORIGINS`. The backend logs a security warning if started with `DEBUG=false` while default secrets are still in place.
2. **Build & run:** `docker compose up --build -d`.
3. **Model weights** are cached on the `hf_cache` volume, so they download only once. The first analysis after a fresh start takes ~15–30s while models load; subsequent runs are instant.
4. **Persistence:** SQLite DB + uploads live on the `backend_data` volume.
5. **Healthchecks:** the backend exposes `/health`; the compose file wires container healthchecks and `restart: unless-stopped`.

**Split hosting (e.g. Vercel + a backend host):** build the frontend with `NEXT_PUBLIC_API_URL` / `NEXT_PUBLIC_SITE_URL` pointing at your domains, and host the backend (FastAPI + ML models) somewhere with enough RAM/disk for PyTorch + model weights. Set the backend's `CORS_ORIGINS` to your frontend origin.

### User login (Google & Facebook)

Analyzing media and viewing the dashboard/reports require a signed-in user.
Login uses **Auth.js (NextAuth v5)** with Google and Facebook providers and a JWT
session — no database required. The `/admin` portal keeps its own separate auth.

Set these on the **frontend** (e.g. `frontend/.env.local` for dev, or the
`frontend` service env in production):

```bash
AUTH_SECRET=...          # openssl rand -base64 32
AUTH_TRUST_HOST=true     # when not on Vercel
AUTH_GOOGLE_ID=...        AUTH_GOOGLE_SECRET=...
AUTH_FACEBOOK_ID=...      AUTH_FACEBOOK_SECRET=...
```

**Google** — [console.cloud.google.com](https://console.cloud.google.com/apis/credentials) → Create OAuth client ID (Web application). Add authorized redirect URI:
`https://your-domain.com/api/auth/callback/google` (and `http://localhost:3000/api/auth/callback/google` for dev).

**Facebook** — [developers.facebook.com](https://developers.facebook.com/apps) → create an app → add **Facebook Login** → set Valid OAuth Redirect URI:
`https://your-domain.com/api/auth/callback/facebook`.

Until credentials are set, the login page shows a "not configured" notice and
the providers list is empty — the rest of the app still runs. Providers appear
automatically once their env vars are present. Protected routes (`/analyze`,
`/dashboard`, `/report/*`) redirect unauthenticated users to `/login`.

> Note: gating is enforced in the Next.js layer (`proxy.ts`). The FastAPI upload
> endpoint itself is not yet token-gated; wire the session token through to the
> API if you need server-side enforcement.

### SEO

`metadataBase`, canonical URLs, Open Graph + Twitter cards (dynamic OG image), JSON-LD (`WebApplication`), `sitemap.xml`, `robots.txt`, and a web manifest are all generated from `NEXT_PUBLIC_SITE_URL`. App/private routes (`/admin`, `/dashboard`, `/report/*`) are `noindex`.

## What Works

| Feature | Route | Notes |
|---------|-------|-------|
| Landing page | `/` | Static marketing UI |
| Upload & analyze | `/analyze` | ML AI-detection model + forensic pipeline (EXIF, ELA, compression, texture) |
| Live reports | `/report/[id]` | Persisted in SQLite, polls until complete |
| Sample report | `/sample-report` | Demo with local AI assistant |
| User dashboard | `/dashboard` | Live stats + analysis history from API |
| Admin dashboard | `/admin` | Scan metrics and verdict breakdown |
| PDF export | Report page | Downloads via `/api/v1/analysis/{id}/pdf` |
| Forensic assistant | Report page | Q&A based on actual report evidence |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/analysis/upload` | Upload media (returns `queued`) |
| `GET` | `/api/v1/analysis/{id}/status` | Poll analysis status |
| `GET` | `/api/v1/analysis/{id}/report` | Get completed report |
| `GET` | `/api/v1/analysis/{id}/media` | Serve uploaded file |
| `GET` | `/api/v1/analysis/{id}/pdf` | Download PDF report |
| `POST` | `/api/v1/analysis/{id}/ask` | Forensic AI assistant |
| `GET` | `/api/v1/analysis` | List all analyses |
| `GET` | `/api/v1/analysis/stats/dashboard` | User dashboard stats |
| `GET` | `/api/v1/analysis/stats/admin` | Admin metrics |
| `GET` | `/health` | Health check |

## Architecture

```
truthlens/
├── frontend/     Next.js 16 + React 19 + Tailwind CSS
├── backend/      FastAPI + SQLite + Pillow forensics
├── scripts/      start-backend.sh, start-frontend.sh
└── docker-compose.yml
```

## Forensic Analysis

The backend runs real file inspection (not random scores):

- **Images:** A benchmarked **2-model neural ensemble** (`haywoodsloan/ai-image-detector-deploy` + `Organika/sdxl-detector`) as the authoritative signal, corroborated by EXIF, Error Level Analysis (ELA), Laplacian texture-noise, AI-dimension and compression analysis. Speculative heuristic flags are suppressed when the ensemble is confident, avoiding false positives on real (e.g. WhatsApp-compressed) photos.
- **Audio:** A **wav2vec2 voice-clone/deepfake model** (`MelodyMachine/Deepfake-audio-detection-V2`) as the authoritative signal, plus TTS sample-rate, dynamic-range/RMS, channel & duration heuristics. Decodes WAV/MP3/AAC/FLAC via librosa with a bundled-ffmpeg fallback.
- **Video:** **Frame-sampled ML** — OpenCV/imageio extracts frames, the image ensemble scores AI generation, and a **ViT deepfake classifier** (`Wvolf/ViT_Deepfake_Detection`) scores face-swap manipulation. Audio-only containers are routed to the voice-clone model.

Every report includes a **transparency block** showing per-model scores, contributing signals, the scoring method, and the confidence basis. Models load lazily (and warm up in the background at startup) and the system gracefully falls back to heuristics if `torch`/`transformers` are unavailable.

### Admin portal

The admin dashboard (`/admin`) is protected by **JWT email/password auth**. Credentials come from `ADMIN_EMAIL` / `ADMIN_PASSWORD` env vars (bcrypt-hashed at startup). `POST /auth/login` returns a bearer token; `/analysis/stats/admin` requires it. Log in at `/admin/login`.

Results are persisted in SQLite and survive server restarts.

## Environment

**Frontend** (`frontend/.env.local`):
```
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

**Backend** (`backend/.env`):
```
DATABASE_URL=sqlite:///./data/truthlens.db
UPLOAD_DIR=./data/uploads
PUBLIC_API_URL=http://localhost:8000/api/v1
```

## Disclaimer

AI-generated content detection is probabilistic. Results are based on forensic indicators and machine learning models and should be used as supporting evidence rather than definitive proof.

## Roadmap

- OAuth authentication (Google, Facebook, magic link)
- Deep learning models for video (frame-level deepfake detection) and audio (voice-clone/Whisper)
- Celery async workers with Redis/RabbitMQ
- Stripe billing integration
- PostgreSQL for production deployments
