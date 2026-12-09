import { getSimulatedCtbResponse } from '../data/mockCtbResponses';

/**
 * Configuração da camada de comunicação preparada para futura integração com FastAPI.
 *
 * Quando o backend FastAPI estiver ativo, defina no arquivo `.env`:
 *   VITE_USE_MOCK_API=false
 *   VITE_API_BASE_URL=http://localhost:8000/api/v1
 */
export const API_CONFIG = {
  baseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  useMock: import.meta.env.VITE_USE_MOCK_API !== 'false',
};

/**
 * Contrato esperado para o futuro endpoint FastAPI (`POST /api/v1/chat/messages`):
 *
 * Request JSON:
 * {
 *   "conversation_id": "string",
 *   "message": "string",
 *   "history": [{ "role": "user" | "assistant", "content": "string" }],
 *   "response_style": "detailed" | "concise"
 * }
 *
 * Response JSON:
 * {
 *   "content": "string (Markdown)",
 *   "sources": [
 *     { "code": "Art. 218 do CTB", "title": "string", "reference": "string" }
 *   ]
 * }
 */
export async function sendChatMessage({
  conversationId,
  message,
  history = [],
  settings = {},
  signal,
}) {
  if (API_CONFIG.useMock) {
    // Simula latência realista de processamento da IA (entre 850ms e 1350ms)
    const simulatedDelay = 850 + Math.floor(Math.random() * 500);

    await new Promise((resolve, reject) => {
      const timer = setTimeout(resolve, simulatedDelay);
      if (signal) {
        signal.addEventListener(
          'abort',
          () => {
            clearTimeout(timer);
            reject(new DOMException('Requisição cancelada', 'AbortError'));
          },
          { once: true }
        );
      }
    });

    return getSimulatedCtbResponse(message, {
      responseStyle: settings.responseStyle || 'detailed',
    });
  }

  // Integração HTTP real preparada para o backend FastAPI
  const response = await fetch(`${API_CONFIG.baseUrl}/chat/messages`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      conversation_id: conversationId,
      message,
      history: history.map((item) => ({
        role: item.role,
        content: item.content,
      })),
      response_style: settings.responseStyle || 'detailed',
    }),
    signal,
  });

  if (!response.ok) {
    const errorPayload = await response.json().catch(() => ({}));
    throw new Error(
      errorPayload.detail || `Falha ao comunicar com o servidor (${response.status})`
    );
  }

  const data = await response.json();
  return {
    id: data.message_id,
    content: data.content || '',
    sources: Array.isArray(data.sources) ? data.sources : [],
  };
}

/**
 * Envia avaliação de utilidade da resposta (`POST /api/v1/chat/feedback` no FastAPI).
 */
export async function sendFeedbackToApi({ conversationId, messageId, rating }) {
  if (API_CONFIG.useMock) {
    return { status: 'stored_locally', conversationId, messageId, rating };
  }

  const response = await fetch(`${API_CONFIG.baseUrl}/chat/feedback`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      conversation_id: conversationId,
      message_id: messageId,
      rating,
    }),
  });

  if (!response.ok) {
    throw new Error('Não foi possível registrar a avaliação no servidor.');
  }

  return response.json();
}
