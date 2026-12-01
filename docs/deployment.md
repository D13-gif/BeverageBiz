# Deployment

## Vercel: frontend and backend in one project

The root `vercel.json` uses Vercel Services (currently Beta) to build the Vite
frontend and FastAPI backend together. `/api/*` requests are routed to FastAPI;
all other paths go to the frontend service.

### Manual Vercel setup

1. Import `D13-gif/BeverageBiz` from the Vercel dashboard.
2. Set **Root Directory** to the repository root (`.`) and connect the Vercel
   project to the `main` branch.
3. Make sure Vercel Services is available for the project. The committed
   `vercel.json` defines the frontend and backend services; do not override the
   per-service build settings in the dashboard.
4. Before the first deploy, configure `DATABASE_URL` to a persistent
   PostgreSQL database for each Vercel environment. Do not use the example
   SQLite URL in Vercel: serverless local files are not durable across
   instances or deployments.
   For Supabase Transaction Pooler, use its connection string and port `6543`.
   The backend normalizes `postgresql://` and `postgresql+psycopg://` schemes
   to `postgresql+psycopg2://` to use the installed `psycopg2-binary` driver;
   the host, credentials, port, database, and query parameters are preserved.
5. Configure `MAX_UPLOAD_BYTES` (for example `10485760`) and, if direct
   cross-origin clients will call the API, `CORS_ALLOWED_ORIGINS` with the
   deployed frontend origin. The frontend and backend share one origin through
   Vercel routing, so no production `VITE_API_BASE_URL` is needed.
6. Deploy from the Vercel dashboard. The initial backend startup creates the
   schema and seeds the built-in dataset, default parameters, and scenarios.

The `.python-version` file selects Python 3.12. Root `requirements.txt` lists
runtime dependencies only; test and development dependencies remain in
`backend/requirements.txt`. Keep the backend service's custom install command
unset so Vercel can optimize the Python function bundle. The backend service
explicitly bundles `dataset/processed/coffee_daily_dataset.csv`, which the
built-in dataset uses.

### Deployment limitation: uploaded datasets

The built-in processed dataset can be read from the deployment bundle. Uploaded
files and generated preprocessing outputs currently use local filesystem
storage; Vercel Function filesystems are not persistent. Do not rely on dataset
upload/preprocessing in production until a durable object-storage integration
is implemented. The PostgreSQL database alone does not persist uploaded files.

### Production smoke checks

- `https://<deployment>/api/health`
- `https://<deployment>/api/dashboard`
- `https://<deployment>/api/observed-daily`
- `https://<deployment>/api/scenarios`
- `https://<deployment>/` and all eight pages
- Run a short simulation and verify that it appears under Reports
- Verify CSV export returns a downloaded file

## Local development

Backend:

```powershell
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

Frontend:

```powershell
cd frontend
npm ci
npm run dev
```

For local development, copy `frontend/.env.example` to `frontend/.env.local`;
it points the frontend to `http://127.0.0.1:8000`. Keep environment files and
database credentials out of Git.
