// 对话 API
import { apiClient } from './client';
import type { SessionState } from '../types';

// 同步执行 Agent
export const runAgent = async (
  session_id: string,
  data: { user_id: string; content: string }
): Promise<SessionState> => {
  return apiClient.post(`/chat/${session_id}/run`, data);
};

// 流式执行 Agent（SSE）
export const streamAgent = (
  session_id: string,
  data: { user_id: string; content: string },
  onEvent: (event: { node: string; state: any }) => void,
  onDone: () => void,
  onError: (error: string) => void
): EventSource => {
  const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
  const url = `${API_BASE_URL}/api/v1/chat/${session_id}/stream`;

  // SSE 不支持 POST body，使用 fetch + ReadableStream
  const controller = new AbortController();

  fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
    signal: controller.signal,
  })
    .then(async (response) => {
      const reader = response.body?.getReader();
      if (!reader) throw new Error('No response body');

      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6);
            if (data === '[DONE]') {
              onDone();
              return;
            }
            try {
              const parsed = JSON.parse(data);
              if (parsed.error) {
                onError(parsed.error);
              } else {
                onEvent(parsed);
              }
            } catch (e) {
              console.error('SSE parse error:', e);
            }
          }
        }
      }
      onDone();
    })
    .catch((error) => {
      if (error.name !== 'AbortError') {
        onError(error.message);
      }
    });

  // 返回一个伪 EventSource 对象，支持关闭
  return {
    close: () => controller.abort(),
  } as unknown as EventSource;
};
