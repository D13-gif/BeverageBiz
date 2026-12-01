# BeverageBiz Analytics

Research application for coffee-shop demand, inventory, production, and
profitability simulation using Maven Roasters observations.

## Repository structure

```text
backend/                 FastAPI API and simulation model
dataset/processed/       Daily source dataset required by the built-in scenario
docs/                    Deployment, API mapping, and test notes
frontend/                React + TypeScript + Vite application
backend_entrypoint.py    Vercel FastAPI entrypoint
requirements.txt         Vercel Python dependency entry
vercel.json              Combined Vercel Services configuration
```

Raw transaction data, notebooks, local databases, generated experiment
outputs, and workspace-specific helper files are intentionally not part of
this deployable repository snapshot.

## Run locally

Install backend dependencies and start FastAPI:

```powershell
python -m pip install -r backend\requirements.txt
Set-Location backend
python -m uvicorn app.main:app --reload --port 8000
```

In another terminal, configure and start the frontend:

```powershell
Copy-Item frontend\.env.example frontend\.env.local
Set-Location frontend
npm ci
npm run dev
```

The local frontend example uses `http://127.0.0.1:8000`. Keep environment
files and database credentials out of Git.

## Validation

```powershell
Set-Location backend
python -m pytest -q
Set-Location ..\frontend
npm run build
npm run lint
```

## Deploy

The root `vercel.json` configures the Vite frontend and FastAPI backend as
Vercel Services in one deployment. See [docs/deployment.md](docs/deployment.md)
for manual setup and required environment variables.

Use persistent PostgreSQL for Vercel. Dataset upload/preprocessing requires
durable object storage and is intentionally unavailable on Vercel until that
integration is added. The built-in daily dataset remains bundled with the app.
