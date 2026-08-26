// 会话 API
import { apiClient } from './client';
import type { SessionInfo, SessionState } from '../types';

// 创建会话
export const createSession = async (data: {
  user_id: string;
  user_input: string;
  project_id?: string;
  auto_mode?: boolean;
}): Promise<SessionInfo> => {
  return apiClient.post('/sessions', data);
};

// 获取会话列表
export const listSessions = async (
  user_id: string,
  limit = 50,
  offset = 0
): Promise<{ items: SessionInfo[]; total: number }> => {
  return apiClient.get('/sessions', { params: { user_id, limit, offset } });
};

// 获取会话状态
export const getSessionState = async (session_id: string): Promise<SessionState> => {
  return apiClient.get(`/sessions/${session_id}`);
};

// 删除会话
export const deleteSession = async (session_id: string): Promise<void> => {
  return apiClient.delete(`/sessions/${session_id}`);
};
