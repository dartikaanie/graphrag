# Dashboard (terpisah dari pipeline tesis)

Alat bantu untuk menjalankan dan memantau run serta melihat hasil. Tidak diperlukan untuk mereproduksi angka tesis.
Isi folder ini adalah **symlink**.

| Isi | Lokasi asli | Menjalankan |
|---|---|---|
| `backend/` | `backend/` (FastAPI) | `cd backend && uvicorn app.main:app` |
| `frontend/` | `frontend/` (React + Vite) | `cd frontend && npm run dev` |
| `docs/PLAN_UI_UX.md` | `docs/PLAN_UI_UX.md` | rancangan arsitektur dan UI |

Test backend: `cd backend && pytest tests`.
