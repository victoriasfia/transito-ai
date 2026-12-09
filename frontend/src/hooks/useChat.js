import { useState, useCallback, useMemo, useRef } from 'react';
import { useLocalStorage } from './useLocalStorage';
import { sendChatMessage, sendFeedbackToApi } from '../services/chatService';

const STORAGE_KEYS = {
  CONVERSATIONS: 'transito_ai_conversations_v1',
  SETTINGS: 'transito_ai_settings_v1',
};

const DEFAULT_SETTINGS = {
  showSourcesByDefault: true,
  responseStyle: 'detailed', // 'detailed' | 'concise'
  enterToSend: true,
};

const INITIAL_SAMPLE_CONVERSATIONS = [
  {
    id: 'sample-cnh-pontos',
    title: 'Suspensão por pontos na CNH',
    createdAt: '2026-12-08T14:20:00.000Z',
    updatedAt: '2026-12-08T14:20:05.000Z',
    messages: [
      {
        id: 'msg-sample-user-1',
        role: 'user',
        content: 'Com quantos pontos a CNH é suspensa pelas regras atuais do CTB?',
        createdAt: '2026-12-08T14:20:00.000Z',
      },
      {
        id: 'msg-sample-ai-1',
        role: 'assistant',
        content: `### Limite de Pontos para Suspensão da CNH

Com a atualização trazida pela **Lei nº 14.071/2020** ao **Art. 261, inciso I do CTB**, o limite de pontos acumulados no período de **12 meses** passou a ser **escalonado**, variando conforme a quantidade de infrações **gravíssimas** cometidas pelo condutor:

* **40 pontos:** caso não conste **nenhuma** infração gravíssima nos últimos 12 meses.
* **30 pontos:** caso conste **1 (uma)** infração gravíssima nos últimos 12 meses.
* **20 pontos:** caso constem **2 (duas) ou mais** infrações gravíssimas nos últimos 12 meses.

#### Regra Especial para Motoristas Profissionais (EAR)
Condutores que exercem atividade remunerada ao veículo (**EAR** registrado na CNH) possuem o limite fixo de **40 pontos**, **independentemente** da natureza ou quantidade de infrações gravíssimas registradas.`,
        sources: [
          {
            code: 'Art. 261, I, a, b, c e § 5º do CTB',
            title: 'Imposição da penalidade de suspensão do direito de dirigir por pontuação',
            reference: 'Lei nº 9.503/1997 (redação dada pela Lei nº 14.071/2020)',
          },
          {
            code: 'Art. 259 do CTB',
            title: 'Contagem de pontos por natureza da infração',
            reference: 'Lei nº 9.503/1997',
          },
        ],
        rating: null,
        createdAt: '2026-12-08T14:20:05.000Z',
      },
    ],
  },
];

function generateId(prefix = 'id') {
  if (typeof crypto !== 'undefined' && crypto.randomUUID) {
    return `${prefix}-${crypto.randomUUID()}`;
  }
  return `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
}

function buildConversationTitle(messageText) {
  const cleaned = messageText.replace(/\s+/g, ' ').trim();
  if (cleaned.length <= 44) return cleaned;
  return `${cleaned.slice(0, 44).trim()}...`;
}

/**
 * Hook principal de gerenciamento do chat, histórico de conversas e preferências.
 */
export function useChat() {
  const [conversations, setConversations] = useLocalStorage(
    STORAGE_KEYS.CONVERSATIONS,
    INITIAL_SAMPLE_CONVERSATIONS
  );
  const [settings, setSettings] = useLocalStorage(
    STORAGE_KEYS.SETTINGS,
    DEFAULT_SETTINGS
  );

  // null representa a tela inicial ("Nova conversa" com boas-vindas e sugestões)
  const [activeConversationId, setActiveConversationId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const abortControllerRef = useRef(null);

  const activeConversation = useMemo(
    () => conversations.find((conv) => conv.id === activeConversationId) || null,
    [conversations, activeConversationId]
  );

  const startNewConversation = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsLoading(false);
    setError(null);
    setActiveConversationId(null);
  }, []);

  const selectConversation = useCallback((conversationId) => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsLoading(false);
    setError(null);
    setActiveConversationId(conversationId);
  }, []);

  const deleteConversation = useCallback(
    (conversationId) => {
      setConversations((prev) => prev.filter((conv) => conv.id !== conversationId));
      setActiveConversationId((prevActive) =>
        prevActive === conversationId ? null : prevActive
      );
    },
    [setConversations]
  );

  const clearAllConversations = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setConversations([]);
    setActiveConversationId(null);
    setIsLoading(false);
    setError(null);
  }, [setConversations]);

  const sendMessage = useCallback(
    async (rawText) => {
      const trimmedText = rawText.trim();
      if (!trimmedText || isLoading) return;

      setError(null);
      const nowIso = new Date().toISOString();

      const userMessage = {
        id: generateId('msg-user'),
        role: 'user',
        content: trimmedText,
        createdAt: nowIso,
      };

      let targetConversationId = activeConversationId;
      let conversationHistory;

      if (!targetConversationId) {
        targetConversationId = generateId('conv');
        const newConversation = {
          id: targetConversationId,
          title: buildConversationTitle(trimmedText),
          createdAt: nowIso,
          updatedAt: nowIso,
          messages: [userMessage],
        };
        conversationHistory = [userMessage];
        setConversations((prev) => [newConversation, ...prev]);
        setActiveConversationId(targetConversationId);
      } else {
        const currentConv = conversations.find((c) => c.id === targetConversationId);
        conversationHistory = [...(currentConv?.messages || []), userMessage];

        setConversations((prev) => {
          const updatedList = prev.map((conv) =>
            conv.id === targetConversationId
              ? {
                  ...conv,
                  updatedAt: nowIso,
                  messages: [...conv.messages, userMessage],
                }
              : conv
          );
          // Move a conversa atualizada para o topo do histórico
          const activeItem = updatedList.find((c) => c.id === targetConversationId);
          const others = updatedList.filter((c) => c.id !== targetConversationId);
          return activeItem ? [activeItem, ...others] : updatedList;
        });
      }

      const controller = new AbortController();
      abortControllerRef.current = controller;
      setIsLoading(true);

      try {
        const aiReply = await sendChatMessage({
          conversationId: targetConversationId,
          message: trimmedText,
          history: conversationHistory,
          settings,
          signal: controller.signal,
        });

        const assistantMessage = {
          id: aiReply.id || generateId('msg-ai'),
          role: 'assistant',
          content: aiReply.content,
          sources: aiReply.sources || [],
          rating: null,
          createdAt: new Date().toISOString(),
        };

        setConversations((prev) =>
          prev.map((conv) =>
            conv.id === targetConversationId
              ? {
                  ...conv,
                  updatedAt: assistantMessage.createdAt,
                  messages: [...conv.messages, assistantMessage],
                }
              : conv
          )
        );
      } catch (err) {
        if (err.name === 'AbortError') return;
        setError(
          err.message ||
            'Ocorreu um erro ao obter a resposta do assistente. Tente novamente.'
        );
      } finally {
        if (abortControllerRef.current === controller) {
          abortControllerRef.current = null;
          setIsLoading(false);
        }
      }
    },
    [activeConversationId, conversations, isLoading, setConversations, settings]
  );

  const rateMessage = useCallback(
    (messageId, newRating) => {
      if (!activeConversationId) return;

      let resolvedRating = newRating;

      setConversations((prev) =>
        prev.map((conv) => {
          if (conv.id !== activeConversationId) return conv;
          return {
            ...conv,
            messages: conv.messages.map((msg) => {
              if (msg.id !== messageId) return msg;
              resolvedRating = msg.rating === newRating ? null : newRating;
              return { ...msg, rating: resolvedRating };
            }),
          };
        })
      );

      sendFeedbackToApi({
        conversationId: activeConversationId,
        messageId,
        rating: resolvedRating,
      }).catch(() => {
        // Silencia falha de rede secundária para não interromper a experiência local
      });
    },
    [activeConversationId, setConversations]
  );

  const updateSettings = useCallback(
    (partialSettings) => {
      setSettings((prev) => ({ ...prev, ...partialSettings }));
    },
    [setSettings]
  );

  return {
    conversations,
    activeConversation,
    activeConversationId,
    isLoading,
    error,
    settings,
    startNewConversation,
    selectConversation,
    deleteConversation,
    clearAllConversations,
    sendMessage,
    rateMessage,
    updateSettings,
    clearError: () => setError(null),
  };
}
