// PRD API
import { apiClient } from './client';

// 获取 PRD 内容
export const getPRD = async (session_id: string): Promise<{
  session_id: string;
  title: string;
  content: string;
  word_count: number;
  is_final: boolean;
}> => {
  return apiClient.get(`/prd/${session_id}`);
};

// 导出 PRD
export const exportPRD = async (session_id: string, format = 'markdown'): Promise<string> => {
  const response = await apiClient.get(`/prd/${session_id}/export`, {
    params: { format },
    responseType: 'text',
  });
  return response as unknown as string;
};

// 获取各 Agent 产出
export const getAgentOutputs = async (session_id: string): Promise<any> => {
  return apiClient.get(`/prd/${session_id}/agent-outputs`);
};
