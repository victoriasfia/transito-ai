import { getSimulatedCtbResponse } from '../data/mockCtbResponses';

/**
 * Normaliza a URL base da API FastAPI para evitar erros comuns de deploy no Render:
 * - Aceita `VITE_API_BASE_URL` completa (ex: https://meu-backend.onrender.com/api/v1)
 * - Aceita URL sem `/api/v1` ou com barra final (ex: https://meu-backend.onrender.com/)
 * - Aceita `VITE_BACKEND_HOST` injetado via Blueprint do Render (ex: meu-backend.onrender.com)
 */
const PRODUCTION_DEFAULT_API_URL =
  'https://transito-ai-backend.onrender.com/api/v1';
const LOCAL_DEFAULT_API_URL = 'http://localhost:8000/api/v1';

function resolveApiBaseUrl() {
  const explicitUrl = (import.meta.env.VITE_API_BASE_URL || '').trim();
  const renderHost = (import.meta.env.VITE_BACKEND_HOST || '').trim();
  const raw = explicitUrl || renderHost;

  if (!raw) {
    return import.meta.env.PROD
      ? PRODUCTION_DEFAULT_API_URL
      : LOCAL_DEFAULT_API_URL;
  }

  let normalized = raw.replace(/\/+$/, '');
  if (!/^https?:\/\//i.test(normalized)) {
    const protocol =
      normalized.startsWith('localhost') || normalized.startsWith('127.0.0.1')
        ? 'http://'
        : 'https://';
    normalized = `${protocol}${normalized}`;
  }

  if (!normalized.endsWith('/api/v1')) {
    normalized = `${normalized}/api/v1`;
  }

  return normalized;
}

/**
 * Define se o modo simulado deve ser usado:
 * - Se `VITE_USE_MOCK_API` for explicitamente "true", usa mock.
 * - Se `VITE_USE_MOCK_API` for "false" OU se uma URL de API de produção estiver configurada, usa a API real.
 */
function resolveUseMock() {
  const flag = (import.meta.env.VITE_USE_MOCK_API || '').trim().toLowerCase();
  if (flag === 'true') return true;
  if (flag === 'false') return false;

  if (import.meta.env.PROD) {
    return false;
  }

  const hasRemoteApi = Boolean(
    (import.meta.env.VITE_API_BASE_URL || '').trim() ||
      (import.meta.env.VITE_BACKEND_HOST || '').trim()
  );
  return !hasRemoteApi;
}

export const API_CONFIG = {
  baseUrl: resolveApiBaseUrl(),
  useMock: resolveUseMock(),
};

let warmupTriggered = false;

/**
 * No plano gratuito do Render, o Web Service do backend hiberna após 15 min sem tráfego.
 * Este ping silencioso desperta o container assim que o usuário abre a interface.
 */
export function warmupBackend() {
  if (API_CONFIG.useMock || warmupTriggered) return;
  warmupTriggered = true;

  fetch(`${API_CONFIG.baseUrl}/health`, {
    method: 'GET',
    mode: 'cors',
    cache: 'no-store',
  }).catch(() => {
    // Silencioso: apenas aciona o wake-up do container no Render Free
  });
}

export async function sendChatMessage({
  conversationId,
  message,
  history = [],
  settings = {},
  signal,
}) {
  if (API_CONFIG.useMock) {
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

  let response;
  try {
    response = await fetch(`${API_CONFIG.baseUrl}/chat/messages`, {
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
  } catch (err) {
    if (err.name === 'AbortError') throw err;
    throw new Error(
      'Não foi possível conectar ao servidor. No plano gratuito do Render, o backend pode levar até 50s para despertar no primeiro acesso — tente novamente em alguns segundos.',
      { cause: err }
    );
  }

  if (!response.ok) {
    const errorPayload = await response.json().catch(() => ({}));
    if (response.status === 502 || response.status === 503 || response.status === 504) {
      throw new Error(
        'O servidor gratuito no Render está despertando de inatividade. Aguarde alguns instantes e envie novamente.'
      );
    }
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
