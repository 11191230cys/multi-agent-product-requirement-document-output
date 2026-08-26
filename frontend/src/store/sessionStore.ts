// 会话状态管理
import { create } from 'zustand';
import type { SessionInfo, SessionState } from '../types';
import * as sessionApi from '../api/session';

interface SessionStore {
  // 当前会话
  currentSessionId: string | null;
  currentSession: SessionInfo | null;
  currentState: SessionState | null;

  // 会话列表
  sessions: SessionInfo[];
  total: number;

  // 加载状态
  loading: boolean;
  error: string | null;

  // 操作
  setCurrentSession: (id: string | null) => void;
  createSession: (user_id: string, user_input: string, auto_mode?: boolean) => Promise<SessionInfo>;
  fetchSessions: (user_id: string) => Promise<void>;
  fetchSessionState: (session_id: string) => Promise<SessionState | null>;
  updateState: (state: Partial<SessionState>) => void;
  clearError: () => void;
}

export const useSessionStore = create<SessionStore>((set, get) => ({
  currentSessionId: null,
  currentSession: null,
  currentState: null,
  sessions: [],
  total: 0,
  loading: false,
  error: null,

  setCurrentSession: (id) => {
    set({ currentSessionId: id });
    if (id) {
      get().fetchSessionState(id);
    }
  },

  createSession: async (user_id, user_input, auto_mode = false) => {
    set({ loading: true, error: null });
    try {
      const session = await sessionApi.createSession({
        user_id,
        user_input,
        auto_mode,
      });
      set({
        currentSessionId: session.id,
        currentSession: session,
        loading: false,
      });
      return session;
    } catch (error: any) {
      set({ error: error.message, loading: false });
      throw error;
    }
  },

  fetchSessions: async (user_id) => {
    set({ loading: true });
    try {
      const result = await sessionApi.listSessions(user_id);
      set({ sessions: result.items, total: result.total, loading: false });
    } catch (error: any) {
      set({ error: error.message, loading: false });
    }
  },

  fetchSessionState: async (session_id) => {
    set({ loading: true });
    try {
      const state = await sessionApi.getSessionState(session_id);
      set({ currentState: state, loading: false });
      return state;
    } catch (error: any) {
      set({ error: error.message, loading: false });
      return null;
    }
  },

  updateState: (partial) => {
    const { currentState } = get();
    if (currentState) {
      set({ currentState: { ...currentState, ...partial } });
    }
  },

  clearError: () => set({ error: null }),
}));
