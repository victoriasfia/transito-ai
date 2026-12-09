# TrânsitoAI — Frontend (React + Vite + Material UI)

Interface de chat conversacional especializada em normas de trânsito brasileiras (**Código de Trânsito Brasileiro — Lei nº 9.503/1997** e resoluções do **CONTRAN**).

## Tecnologias

- **React** (JavaScript + React Hooks)
- **Vite**
- **Material UI (`@mui/material` + `@mui/icons-material`)**
- **React Markdown (`react-markdown` + `remark-gfm`)**

## Estrutura do Projeto

```text
src/
├── components/
│   ├── Chat/
│   │   ├── LegalReferences.jsx   # Exibição de fontes e artigos do CTB/CONTRAN
│   │   ├── MessageInput.jsx      # Campo de envio (Enter / Shift+Enter / Loading)
│   │   ├── MessageItem.jsx       # Blocos de mensagens, Markdown, copiar e avaliar
│   │   ├── MessageList.jsx       # Lista rolável de mensagens e indicador da IA
│   │   └── WelcomeScreen.jsx     # Boas-vindas e sugestões de perguntas do CTB
│   ├── Header/
│   │   └── ChatHeader.jsx        # Cabeçalho responsivo e controle da sidebar
│   ├── Settings/
│   │   └── SettingsDialog.jsx    # Modal de preferências e gestão do histórico
│   └── Sidebar/
│       └── Sidebar.jsx           # Sidebar escura, Nova conversa, histórico e exclusão
├── data/
│   └── mockCtbResponses.js       # Base simulada de respostas jurídicas do CTB
├── hooks/
│   ├── useChat.js                # Estado principal do chat e ações
│   └── useLocalStorage.js        # Persistência sincronizada no navegador
├── services/
│   └── chatService.js            # Camada de comunicação preparada para FastAPI
├── theme/
│   └── theme.js                  # Tema personalizado MUI (azul, branco, cinza e sidebar escura)
├── App.jsx
└── main.jsx
```

## Como Executar

```bash
cd frontend
npm install
npm run dev
```

## Futura Integração com FastAPI

A aplicação já possui uma camada de serviço desacoplada em `src/services/chatService.js`. Para alternar do modo simulado local para um backend **FastAPI**, crie um arquivo `.env` baseado em `.env.example`:

```env
VITE_USE_MOCK_API=false
VITE_API_BASE_URL=http://localhost:8000/api/v1
```
