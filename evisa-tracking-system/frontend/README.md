# Frontend — E-Visa Tracking System

React + Vite + Tailwind CSS SPA. For the full project overview and demo walkthrough, see the [root README](../README.md).

## Quick start

```powershell
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open: http://127.0.0.1:5173

**Requires backend** running on port 8000.

## Stack

- React 19, Vite 6, Tailwind CSS 4
- React Router 7, Axios

## Scripts

| Command | Description |
|---------|-------------|
| `npm run dev` | Development server |
| `npm run build` | Production build |
| `npm run preview` | Preview production build |

## Folder structure

```
src/
├── api/           # axios.js + API modules (auth, visa, admin, officer, …)
├── components/    # Layout, cards, badges, role navs
├── context/       # AuthContext
├── pages/         # Route pages per role
├── routes/        # AppRoutes.jsx
└── utils/         # auth, format, daysLeft helpers
```

## Environment

```
VITE_API_URL=http://127.0.0.1:8000/api/v1
```

## Role routes

| Role | Dashboard |
|------|-----------|
| Traveller | `/traveller/dashboard` |
| Admin | `/admin/dashboard` |
| Officer | `/officer/dashboard` |

See [root README](../README.md#frontend-pages) for all routes.
