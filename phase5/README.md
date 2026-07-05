# AuraSync — Phase 5: React Frontend

Mobile-first web app that calls the Phase 4 FastAPI backend.
Built with React 18 + Vite + React Router.

---

## Pages

| Route | Page | What it does |
|-------|------|-------------|
| `/` | Home | Landing page with how-it-works steps |
| `/compose` | Compose | Draft a message, pick recipient, click Check Aura |
| `/personas` | Personas | List, view, and delete stored Persona Cards |
| `/upload` | Upload chat | Drag-and-drop WhatsApp .txt export → extract persona |

---

## Structure

```
phase5/
├── src/
│   ├── api/
│   │   └── client.js          ← all HTTP calls to Phase 4 backend
│   ├── components/
│   │   ├── AlertCard.jsx/css   ← single friction alert display
│   │   ├── FrictionMeter.jsx/css ← animated 0–10 score bar
│   │   ├── RewriteCard.jsx/css  ← before/after message comparison
│   │   └── Spinner.jsx/css      ← loading spinner
│   ├── pages/
│   │   ├── HomePage.jsx/css    ← landing page
│   │   ├── ComposePage.jsx/css ← main drafting + simulation UI
│   │   ├── PersonasPage.jsx/css ← persona list and management
│   │   └── UploadPage.jsx/css  ← chat export uploader
│   ├── App.jsx/css             ← routing + sidebar nav
│   ├── index.css               ← design tokens + global styles
│   └── main.jsx                ← React entry point
├── index.html
├── vite.config.js
└── package.json
```

---

## Setup and running

### Prerequisites
- Node.js 18+ (install via `brew install node`)
- Phase 4 backend running on http://localhost:8000

### Install and start

```bash
cd aurasync/phase5

# Install dependencies
npm install

# Start dev server (proxies /api → http://localhost:8000)
npm run dev
```

Open **http://localhost:3000** in your browser.

### Build for production
```bash
npm run build
npm run preview    # preview the production build locally
```

---

## How the frontend connects to the backend

All API calls are in `src/api/client.js` using the `/api` prefix.
Vite's dev server proxies `/api/*` to `http://localhost:8000/*`
so there are no CORS issues during development.

The proxy is configured in `vite.config.js`:
```js
proxy: {
  '/api': {
    target: 'http://localhost:8000',
    rewrite: (path) => path.replace(/^\/api/, ''),
  }
}
```

---

## Workflow

1. Start Phase 4 backend: `cd phase4 && python run_phase4.py`
2. Start Phase 5 frontend: `cd phase5 && npm run dev`
3. Open http://localhost:3000
4. Go to Upload → drag your WhatsApp .txt → Extract Persona Card
5. Go to Compose → select recipient → type draft → Check Aura
6. Review friction report → copy optimised message → send
