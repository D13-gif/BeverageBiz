# Deployment

## Backend
Backend FastAPI harus dijalankan sebagai layanan terpisah yang mendukung proses Python, atau diintegrasikan ke runtime yang mendukung Python.
Himpun environment berikut:

- `DATABASE_URL`
- `CORS_ALLOWED_ORIGINS`
- `MAX_UPLOAD_BYTES`

Tidak ada secret yang boleh ditulis di frontend.

## Frontend
Frontend React adalah aplikasi Vite. Konfigurasikan `VITE_API_BASE_URL` sebagai URL backend produksi.

```bash
cd BeverageBiz-Research/frontend
npm install
npm run build
```

Deploy `frontend/dist` atau folder `frontend` melalui Vercel. Sebelum menyatakan deployment berhasil, uji:

- `/health` atau `/api/health`;
- `/api/dashboard`;
- `/api/observed-daily`;
- `/api/scenarios/compare`;
- `/api/evaluation/run`;
- alur unggah/proses dataset.

URL produksi belum dapat dinyatakan berhasil sebelum diuji pada layanan aktual.
