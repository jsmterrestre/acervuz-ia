'use client';

import { useCallback, useRef, useState } from 'react';

export interface SSEEvent {
  type: string;
  data: unknown;
}

interface UseEventSourceOptions {
  onEvent: (event: SSEEvent) => void;
  onError?: (error: Error) => void;
  onOpen?: () => void;
  onClose?: () => void;
}

export function useEventSource() {
  const [isConnected, setIsConnected] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const connect = useCallback(
    async (
      url: string,
      body: Record<string, unknown>,
      options: UseEventSourceOptions
    ) => {
      // Close any existing connection
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }

      const abortController = new AbortController();
      abortControllerRef.current = abortController;

      setError(null);

      try {
        const token =
          typeof window !== 'undefined'
            ? localStorage.getItem('acervuz_token')
            : null;

        const response = await fetch(url, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Accept: 'text/event-stream',
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
          body: JSON.stringify(body),
          signal: abortController.signal,
        });

        if (!response.ok) {
          throw new Error(`SSE connection failed: ${response.status}`);
        }

        if (!response.body) {
          throw new Error('Response body is null');
        }

        setIsConnected(true);
        options.onOpen?.();

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
          const { done, value } = await reader.read();

          if (done) {
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          let currentEventType = '';

          for (const line of lines) {
            if (line.startsWith('event:')) {
              currentEventType = line.slice(6).trim();
            } else if (line.startsWith('data:')) {
              const dataStr = line.slice(5).trim();
              if (dataStr) {
                try {
                  const parsed = JSON.parse(dataStr);
                  options.onEvent({
                    type: currentEventType || parsed.type || 'message',
                    data: parsed.data ?? parsed,
                  });
                } catch {
                  // Plain text data chunk
                  options.onEvent({
                    type: currentEventType || 'content',
                    data: dataStr,
                  });
                }
              }
            } else if (line.trim() === '') {
              currentEventType = '';
            }
          }
        }
      } catch (err) {
        if ((err as Error).name === 'AbortError') {
          // Connection was intentionally closed
          return;
        }
        const error =
          err instanceof Error ? err : new Error('SSE connection error');
        setError(error);
        options.onError?.(error);
      } finally {
        setIsConnected(false);
        options.onClose?.();
        if (abortControllerRef.current === abortController) {
          abortControllerRef.current = null;
        }
      }
    },
    []
  );

  const close = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setIsConnected(false);
  }, []);

  return { connect, close, isConnected, error };
}
