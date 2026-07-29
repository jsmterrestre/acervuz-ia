'use client';

import { useCallback, useState } from 'react';
import { fetchApi, getApiBaseUrl } from '@/lib/api';
import { useEventSource, SSEEvent } from './use-event-source';

// ---------- Types ----------

export interface Source {
  document_id: string;
  document_name: string;
  page_number?: number;
  snippet: string;
  relevance_score: number;
}

export interface ToolResult {
  tool_name: string;
  status: 'ok' | 'error';
  payload?: Record<string, unknown>;
  error?: string;
  arguments?: Record<string, unknown>;
  tool_call_id?: string;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sources?: Source[];
  tool_results?: ToolResult[];
  created_at: string;
}

export interface Conversation {
  id: string;
  title: string;
  last_message_preview: string;
  created_at: string;
  updated_at: string;
}

export type ChatMode = 'qa' | 'summary' | 'draft' | 'checklist';

export interface ChatFilters {
  client?: string;
  case_number?: string;
  doc_type?: string;
}

// ---------- Hook ----------

export function useChat() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<
    string | null
  >(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [sources, setSources] = useState<Source[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isLoadingConversations, setIsLoadingConversations] = useState(false);
  const [streamingContent, setStreamingContent] = useState('');
  const [highlightedSourceIndex, setHighlightedSourceIndex] = useState<
    number | null
  >(null);

  const { connect, close: closeStream, isConnected } = useEventSource();

  // --- Load conversation list ---
  const loadConversations = useCallback(async () => {
    setIsLoadingConversations(true);
    try {
      const data = await fetchApi<{ conversations: Conversation[] }>(
        '/api/chat/conversations'
      );
      setConversations(data.conversations);
    } catch (err) {
      console.error('Failed to load conversations', err);
    } finally {
      setIsLoadingConversations(false);
    }
  }, []);

  // --- Select a conversation and load messages ---
  const selectConversation = useCallback(async (id: string) => {
    setActiveConversationId(id);
    setSources([]);
    setStreamingContent('');
    setHighlightedSourceIndex(null);

    try {
      const data = await fetchApi<{
        id: string;
        title: string;
        messages: Message[];
      }>(`/api/chat/conversations/${id}`);
      setMessages(data.messages);

      // Collect sources from the last assistant message
      const lastAssistant = [...data.messages]
        .reverse()
        .find((m) => m.role === 'assistant');
      if (lastAssistant?.sources) {
        setSources(lastAssistant.sources);
      }
    } catch (err) {
      console.error('Failed to load conversation', err);
    }
  }, []);

  // --- Create new conversation ---
  const createNewConversation = useCallback(() => {
    setActiveConversationId(null);
    setMessages([]);
    setSources([]);
    setStreamingContent('');
    setHighlightedSourceIndex(null);
  }, []);

  // --- Send message with streaming ---
  const sendMessage = useCallback(
    async (
      text: string,
      mode: ChatMode = 'qa',
      filters?: ChatFilters,
      attachedDocumentIds?: number[]
    ) => {
      if (!text.trim() || isLoading) return;

      // Optimistic: add user message
      const userMessage: Message = {
        id: `temp-${Date.now()}`,
        role: 'user',
        content: text,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);
      setStreamingContent('');
      setSources([]);

      let accumulatedContent = '';
      let accumulatedSources: Source[] = [];
      let accumulatedToolResults: ToolResult[] = [];

      await connect(
        `${getApiBaseUrl()}/api/chat/message/stream`,
        {
          message: text,
          conversation_id: activeConversationId,
          mode,
          ...(filters || {}),
          ...(attachedDocumentIds && attachedDocumentIds.length > 0
            ? { attached_document_ids: attachedDocumentIds }
            : {}),
        },
        {
          onEvent: (event: SSEEvent) => {
            switch (event.type) {
              case 'sources': {
                const eventSources = event.data as Source[];
                accumulatedSources = eventSources;
                setSources(eventSources);
                break;
              }
              case 'content': {
                const chunk = event.data as string;
                accumulatedContent += chunk;
                setStreamingContent(accumulatedContent);
                break;
              }
              case 'tool_call_started': {
                // Sinaliza pro usuário que um cálculo está em andamento.
                // O conteúdo de progresso vai no streaming content abaixo.
                const data = event.data as { name: string };
                if (data?.name === 'calcular_progressao_pena') {
                  setStreamingContent(
                    (prev) => prev + '\n_Calculando progressão de regime…_\n'
                  );
                }
                break;
              }
              case 'tool_result': {
                const result = event.data as ToolResult;
                accumulatedToolResults = [...accumulatedToolResults, result];
                break;
              }
              case 'done': {
                const doneData = event.data as {
                  conversation_id: string;
                };
                // Finalize the assistant message
                const assistantMessage: Message = {
                  id: `msg-${Date.now()}`,
                  role: 'assistant',
                  content: accumulatedContent,
                  sources: accumulatedSources,
                  tool_results: accumulatedToolResults.length > 0 ? accumulatedToolResults : undefined,
                  created_at: new Date().toISOString(),
                };

                setMessages((prev) => [...prev, assistantMessage]);
                setStreamingContent('');
                setIsLoading(false);

                // Update active conversation id if it was a new conversation
                if (doneData.conversation_id) {
                  setActiveConversationId(doneData.conversation_id);
                }

                // Refresh conversation list
                loadConversations();
                break;
              }
            }
          },
          onError: () => {
            setIsLoading(false);
            setStreamingContent('');
          },
        }
      );
    },
    [activeConversationId, isLoading, connect, loadConversations]
  );

  // --- Stop streaming ---
  const stopStreaming = useCallback(() => {
    closeStream();
    if (streamingContent) {
      const assistantMessage: Message = {
        id: `msg-${Date.now()}`,
        role: 'assistant',
        content: streamingContent,
        created_at: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMessage]);
      setStreamingContent('');
    }
    setIsLoading(false);
  }, [closeStream, streamingContent]);

  return {
    // State
    conversations,
    activeConversationId,
    messages,
    sources,
    isLoading,
    isLoadingConversations,
    streamingContent,
    isConnected,
    highlightedSourceIndex,

    // Actions
    loadConversations,
    selectConversation,
    createNewConversation,
    sendMessage,
    stopStreaming,
    setHighlightedSourceIndex,
  };
}
