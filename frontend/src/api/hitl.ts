// HITL API
import { apiClient } from './client';
import type { HITLStatus, HITLResolveRequest } from '../types';

// 获取 HITL 状态
export const getHITLStatus = async (session_id: string): Promise<HITLStatus> => {
  return apiClient.get(`/hitl/${session_id}/status`);
};

// 提交 HITL 决策
export const resolveHITL = async (
  session_id: string,
  data: HITLResolveRequest
): Promise<{
  message: string;
  session_id: string;
  action: string;
  current_stage: string;
  hitl_pending: boolean;
  hitl_type: string | null;
  prd_final: boolean;
}> => {
  return apiClient.post(`/hitl/${session_id}/resolve`, data);
};
