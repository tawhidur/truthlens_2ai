# Deploying TruthLens AI on shared cPanel

This guide deploys the app on **shared cPanel hosting** using:

- **Backend** → cPanel **Setup Python App** (Passenger), running in **lite mode**
  (forensic heuristics only — no PyTorch). Shared hosting cannot run the ~2–4 GB
  ML stack; lite mode keeps the same features and reports with lower detection
  accuracy. For full ML accuracy, deploy `requirements.txt` on a VPS/dedicated
  server instead.
- **Frontend** → cPanel **Setup Node.js App** (Passenger), running the Next.js
  standalone server.

> Recommended layout: frontend on your main domain (`https://example.com`) and
> backend on a subdomain (`https://api.example.com`). You can also use a
> subfolder, but a subdomain is cleaner for CORS.

---

## Part A — Backend (Python app, lite mode)

1. **Upload files.** Put the `backend/` contents on the server, e.g.
   `~/truthlens-api/` containing `app/`, `requirements-cpanel.txt`, and
   `passenger_wsgi.py`. Do **not** upload `venv/`, `data/`, or `__pycache__/`.

2. **Create the Python app.** cPanel → *Setup Python App* → *Create Application*:
   - Python version: **3.9+**
   - Application root: `truthlens-api`
   - Application URL: your API subdomain (e.g. `api.example.com`)
   - Application startup file: `passenger_wsgi.py`
   - Application entry point: `application`

3. **Set environment variables** (in the app's *Environment variables* panel):
   | Variable | Value |
   |----------|-------|
   | `ENABLE_ML` | `false` |
   | `DEBUG` | `false` |
   | `PUBLIC_API_URL` | `https://api.example.com/api/v1` |
   | `CORS_ORIGINS` | `["https://example.com"]` |
   | `ADMIN_EMAIL` | your admin email |
   | `ADMIN_PASSWORD` | a strong password |
   | `JWT_SECRET` | a long random string |

4. **Install dependencies.** Open the virtualenv command shown by cPanel
   ("Enter to the virtual environment…"), then:
   ```bash
   pip install -r requirements-cpanel.txt
   ```

5. **Writable data dir.** Ensure `truthlens-api/data/` exists and is writable
   (SQLite DB + uploads live here):
   ```bash
   mkdir -p ~/truthlens-api/data/uploads
   ```

6. **Restart** the app (Setup Python App → *Restart*). Verify:
   ```
   https://api.example.com/health  →  {"status":"healthy",...}
   ```

> **Note on background processing:** analysis runs in a worker thread. In lite
> mode each analysis finishes in well under a second, so this works under
> Passenger. If your host aggressively recycles idle workers, that's fine —
> work completes within the request lifecycle.

---

## Part B — Frontend (Node.js app)

`NEXT_PUBLIC_*` values are **baked in at build time**, so build with the
production values set.

1. **Build locally** (recommended — shared hosts often lack RAM to build):
   ```bash
   cd frontend
   NEXT_PUBLIC_API_URL=https://api.example.com/api/v1 \
   NEXT_PUBLIC_SITE_URL=https://example.com \
   npm ci && npm run build
   ```

2. **Assemble the standalone bundle** into an upload folder, e.g. `deploy/`:
   ```bash
   mkdir -p deploy
   cp -r .next/standalone/* deploy/
   mkdir -p deploy/.next
   cp -r .next/static deploy/.next/static
   cp -r public deploy/public
   ```

3. **Upload** the contents of `deploy/` to e.g. `~/truthlens-web/`. It must
   contain `server.js`, `.next/`, `public/`, and `node_modules/` (the standalone
   bundle includes a trimmed `node_modules`).

4. **Create the Node.js app.** cPanel → *Setup Node.js App* → *Create*:
   - Node version: **20+**
   - Application root: `truthlens-web`
   - Application URL: your main domain
   - Application startup file: `server.js`

5. **Environment variables** (optional at runtime — auth is disabled): if/when
   you re-enable login later, add `AUTH_SECRET`, `AUTH_TRUST_HOST=true`, and the
   Google/Facebook OAuth vars here.

6. **Restart** the Node app and open `https://example.com`.

> Passenger sets the `PORT`; the Next standalone `server.js` listens on it
> automatically — no code changes needed.

---

## Wiring & checks

- **CORS:** backend `CORS_ORIGINS` must list the exact frontend origin
  (`https://example.com`), and the frontend's `NEXT_PUBLIC_API_URL` must point at
  the backend.
- **HTTPS:** issue SSL for both the domain and the API subdomain (cPanel →
  *SSL/TLS Status* / AutoSSL).
- **Smoke test:** open the site → *Start Analysis* → upload an image → you should
  get a report. The report's method will read "Forensic heuristics" (lite mode).
- **Admin:** `/admin` uses its own login (the `ADMIN_EMAIL` / `ADMIN_PASSWORD`
  you set). It is separate from the (currently disabled) user login.

## Upgrading to full ML later

Move the backend to a VPS/dedicated host (4 GB+ RAM, several GB disk), install
`requirements.txt` instead of `requirements-cpanel.txt`, set `ENABLE_ML=true`,
and point the frontend's `NEXT_PUBLIC_API_URL` at it. No code changes required —
the analyzers automatically use the ML ensemble when it's available.
