# Frontend

React + TypeScript frontend shell for the electricity safety tests API.

## Run

```bash
npm install
cp .env.example .env
npm run dev
```

Backend URL is configured through:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Axios sends session cookies automatically via `withCredentials: true`.

## Layers

```text
src/app       app shell, routes, layout, global styles
src/pages     route-level screens
src/features  user actions and flows
src/entities  API methods and domain types
src/shared    reusable API client, UI, config, helpers
```
