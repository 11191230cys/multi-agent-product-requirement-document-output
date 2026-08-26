// 对话页面
import React, { useState, useEffect, useCallback } from 'react';
import { MessageList } from '../components/chat/MessageList';
import { MessageInput } from '../components/chat/MessageInput';
import { AgentStatus } from '../components/common/AgentStatus';
import { HITLPanel } from '../components/hitl/HITLPanel';
import { PRDPreview } from '../components/prd/PRDPreview';
import { useSessionStore } from '../store/sessionStore';
import { useChatStore } from '../store/chatStore';
import * as chatApi from '../api/chat';
import * as hitlApi from '../api/hitl';
import type { HITLStatus } from '../types';

const USER_ID = 'default-user';

export const ChatPage: React.FC = () => {
  const { currentSessionId, currentState, fetchSessionState, updateState } = useSessionStore();
  const { messages, input, isExecuting, setInput, addMessage, setMessages, setExecuting } =
    useChatStore();
  const [hitlStatus, setHitlStatus] = useState<HITLStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (currentSessionId) {
      fetchSessionState(currentSessionId);
      fetchHITLStatus();
    }
  }, [currentSessionId]);

  useEffect(() => {
    if (currentState?.messages) {
      setMessages(currentState.messages);
    }
  }, [currentState?.session_id]);

  const fetchHITLStatus = useCallback(async () => {
    if (!currentSessionId) return;
    try {
      const status = await hitlApi.getHITLStatus(currentSessionId);
      setHitlStatus(status);
    } catch (e) {
      console.error('Fetch HITL status failed:', e);
    }
  }, [currentSessionId]);

  const handleSend = async () => {
    if (!input.trim() || isExecuting) return;

    const userMessage = { role: 'user' as const, content: input.trim() };
    addMessage(userMessage);
    setInput('');
    setError(null);
    setExecuting(true);

    try {
      let sessionId = currentSessionId;

      if (!sessionId) {
        const session = await useSessionStore.getState().createSession(USER_ID, userMessage.content);
        sessionId = session.id;
      }

      const result = await chatApi.runAgent(sessionId, {
        user_id: USER_ID,
        content: userMessage.content,
      });

      updateState(result);
      setMessages(result.messages);

      if (result.hitl_pending) {
        addMessage({
          role: 'assistant',
          content: `已完成 ${result.hitl_type} 阶段，请在上方面板确认。`,
        });
      } else if (result.prd_final) {
        addMessage({
          role: 'assistant',
          content: 'PRD 文档生成完成！可在右侧面板查看和导出。',
        });
      }

      await fetchHITLStatus();
    } catch (err: any) {
      setError(err.message || '执行失败');
      addMessage({
        role: 'assistant',
        content: `执行出错: ${err.message || '未知错误'}`,
      });
    } finally {
      setExecuting(false);
    }
  };

  const handleHITLResolved = async () => {
    await fetchHITLStatus();
    if (currentSessionId) {
      await fetchSessionState(currentSessionId);
    }
  };

  return (
    <div className="h-full flex">
      <div className="w-1/2 flex flex-col border-r border-slate-200">
        <AgentStatus
          currentStage={currentState?.current_stage || 'init'}
          hitlPending={hitlStatus?.pending || false}
          error={error}
        />

        {hitlStatus?.pending && (
          <HITLPanel
            sessionId={currentSessionId!}
            hitlStatus={hitlStatus}
            onResolved={handleHITLResolved}
          />
        )}

        <MessageList messages={messages} isExecuting={isExecuting} />

        <MessageInput
          value={input}
          onChange={setInput}
          onSend={handleSend}
          disabled={isExecuting || hitlStatus?.pending}
          placeholder={
            hitlStatus?.pending
              ? '请先处理上方的人工确认...'
              : '输入你的需求，开始生成 PRD...'
          }
        />
      </div>

      <div className="w-1/2 bg-slate-50">
        <PRDPreview
          sessionId={currentSessionId}
          prdContent={currentState?.prd_final || currentState?.prd_draft}
          isFinal={!!currentState?.prd_final}
        />
      </div>
    </div>
  );
};
