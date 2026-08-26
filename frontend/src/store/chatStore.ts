// 对话状态管理
import { create } from 'zustand';
import type { ChatMessage } from '../types';

interface ChatStore {
  // 消息列表
  messages: ChatMessage[];

  // 输入状态
  input: string;
  isStreaming: boolean;
  isExecuting: boolean;

  // 当前执行的 Agent
  currentAgent: string | null;
  agentOutputs: Record<string, any>;

  // 操作
  setInput: (input: string) => void;
  addMessage: (message: ChatMessage) => void;
  setMessages: (messages: ChatMessage[]) => void;
  setStreaming: (streaming: boolean) => void;
  setExecuting: (executing: boolean) => void;
  setCurrentAgent: (agent: string | null) => void;
  setAgentOutput: (agent: string, output: any) => void;
  clearChat: () => void;
}

export const useChatStore = create<ChatStore>((set) => ({
  messages: [],
  input: '',
  isStreaming: false,
  isExecuting: false,
  currentAgent: null,
  agentOutputs: {},

  setInput: (input) => set({ input }),

  addMessage: (message) =>
    set((state) => ({ messages: [...state.messages, message] })),

  setMessages: (messages) => set({ messages }),

  setStreaming: (isStreaming) => set({ isStreaming }),

  setExecuting: (isExecuting) => set({ isExecuting }),

  setCurrentAgent: (currentAgent) => set({ currentAgent }),

  setAgentOutput: (agent, output) =>
    set((state) => ({
      agentOutputs: { ...state.agentOutputs, [agent]: output },
    })),

  clearChat: () =>
    set({
      messages: [],
      input: '',
      isStreaming: false,
      isExecuting: false,
      currentAgent: null,
      agentOutputs: {},
    }),
}));
