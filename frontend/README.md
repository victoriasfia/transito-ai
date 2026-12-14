# TrânsitoAI — Frontend (React + Vite + Material UI)

Interface de chat conversacional especializada em normas de trânsito brasileiras (**Código de Trânsito Brasileiro — Lei nº 9.503/1997** e resoluções do **CONTRAN**).

## Tecnologias

- **React** (JavaScript + React Hooks)
- **Vite** (com code splitting otimizado)
- **Material UI (`@mui/material` + `@mui/icons-material`)**
- **React Markdown (`react-markdown` + `remark-gfm`)**

## Como Executar Localmente

```bash
cd frontend
npm install
npm run dev
```

## Deploy no Render (Plano Gratuito — Static Site)

No plano gratuito do Render, publique o frontend como **Static Site** (100% gratuito, **não consome as 750 horas mensais** do Web Service e nunca hiberna):

1. No painel do Render, clique em **New +** -> **Static Site** e selecione este repositório.
2. Preencha as configurações de build:
   - **Root Directory:** `frontend`
   - **Build Command:** `npm ci && npm run build`
   - **Publish Directory:** `dist`
3. Em **Environment Variables** do Static Site, adicione:
   - `VITE_USE_MOCK_API` = `false`
   - `VITE_API_BASE_URL` = `https://<sua-url-do-backend>.onrender.com/api/v1`
4. Em **Redirects / Rewrites** (para rotas SPA):
   - **Source:** `/*` | **Destination:** `/index.html` | **Action:** `Rewrite`
5. No serviço do **Backend** no Render, atualize a variável `CORS_ORIGINS` com a URL gerada do seu Static Site (ex.: `https://transito-ai-frontend.onrender.com`).
