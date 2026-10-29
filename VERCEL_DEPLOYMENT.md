# Deploy on Vercel: two projects from one GitHub repo

## Backend
Create Vercel project with Root Directory `server`, framework FastAPI/Other, default build settings. Set `FRONTEND_ORIGINS=https://YOUR-FRONTEND.vercel.app`. `server/pyproject.toml` specifies `main:app`. Test backend `/` and `/docs`.

## Frontend
Create a second Vercel project with Root Directory `clients`, framework Next.js. Set `NEXT_PUBLIC_API_BASE_URL=https://YOUR-BACKEND.vercel.app`, then redeploy.

The old root `vercel.json` with three conflicting services and the duplicate `main copy.py` were removed. Original `main.py` API routes are retained.

## Runtime warnings
Generated PDFs/images are written under `/tmp` on Vercel. `/tmp` is temporary and not reliable for serving files across separate requests; use durable object storage for production reports. Large uploads and CPU-intensive PDF processing may exceed Vercel function limits even if the build succeeds.

Validate locally: `python -m compileall -q server`; from `clients`, run `pnpm install && pnpm run build`; from `server`, install requirements and test `python -c "from main import app; print(app.title)"`.
