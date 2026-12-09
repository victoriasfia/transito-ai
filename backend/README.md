# TrânsitoAI — Backend (FastAPI + PostgreSQL + FAISS + GroqCloud)

Backend modular em Python para consulta conversacional fundamentada, busca semântica (RAG) e análise estruturada de infrações do **Código de Trânsito Brasileiro (CTB — Lei nº 9.503/1997)**.

## Como Rodar Localmente

### 1. Subir o banco PostgreSQL 16 (Podman)

Na raiz do projeto (`/root/transito-ai`):

```bash
podman-compose -f compose.yml up -d
```

### 2. Popular o PostgreSQL e gerar o índice vetorial FAISS

```bash
cd /root/transito-ai/backend
/root/transito-ai/.venv/bin/python -m scripts.ingest_ctb
```

### 3. Configurar a chave `GROQ_API_KEY` (opcional, mas recomendado)

No arquivo `/root/transito-ai/.env`, preencha:

```env
GROQ_API_KEY=gsk_sua_chave_aqui
VITE_USE_MOCK_API=false
```

*(Caso `GROQ_API_KEY` esteja vazia, o backend continua funcionando em modo extrativo fundamentado diretamente nos dispositivos do CTB).*

### 4. Iniciar o servidor FastAPI

```bash
cd /root/transito-ai/backend
/root/transito-ai/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Endpoints Principais

- **Documentação Interativa (Swagger UI):** `http://localhost:8000/docs`
- **Healthcheck / Readiness:** `GET http://localhost:8000/api/v1/health`
- **Busca Semântica no CTB:** `GET http://localhost:8000/api/v1/search?q=recusa+bafometro`
- **Consulta de Infrações:** `GET http://localhost:8000/api/v1/infractions?q=velocidade&severity=gravissima`
- **Chat Conversacional (RAG + Function Calling):** `POST http://localhost:8000/api/v1/chat/messages`
