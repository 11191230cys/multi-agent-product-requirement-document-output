// TypeScript 类型定义

// 会话状态
export interface SessionState {
  session_id: string;
  current_stage: string;
  hitl_pending: boolean;
  hitl_type: string | null;
  requirement: RequirementResult | null;
  competitive_analysis: CompetitiveResult | null;
  function_decomposition: FunctionResult | null;
  technical_evaluation: TechnicalResult | null;
  prd_draft: string | null;
  prd_final: string | null;
  messages: ChatMessage[];
}

// 聊天消息
export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp?: string;
}

// 需求澄清结果
export interface RequirementResult {
  product_name: string;
  target_users: string[];
  core_pain_points: string[];
  usage_scenarios: string[];
  product_goals: string[];
  scope_boundary: { included: string[]; excluded: string[] };
  assumptions: string[];
  raw_clarification: string;
}

// 竞品分析结果
export interface CompetitiveResult {
  competitors: Array<{ name: string; url: string; positioning: string }>;
  comparison_matrix: Record<string, string[]>;
  industry_trends: string[];
  differentiation: string[];
  threats: string[];
  references: Array<{ title: string; url: string; source_type?: string }>;
}

// 功能拆解结果
export interface FunctionResult {
  modules: Array<{ name: string; description: string; sub_functions: string[] }>;
  user_stories: Array<{
    id: string;
    as_a: string;
    i_want: string;
    so_that: string;
    priority: 'P0' | 'P1' | 'P2';
  }>;
  priority_matrix: { P0: string[]; P1: string[]; P2: string[] };
  mvp_scope: string[];
  future_iterations: Record<string, string[]>;
  acceptance_criteria: Record<string, string>;
}

// 技术评估结果
export interface TechnicalResult {
  feasibility: {
    overall: string;
    overall_score: number;
    modules: Record<string, { feasibility: string; score: number; notes: string }>;
  };
  architecture_proposal: Record<string, any>;
  api_boundaries: Array<{ name: string; endpoint: string; description: string; streaming: boolean }>;
  dependencies: { internal: string[]; external: string[]; third_party: string[] };
  risks: Array<{ level: string; description: string; mitigation: string }>;
  tech_stack_suggestion: string[];
  estimation: Record<string, string>;
}

// HITL 状态
export interface HITLStatus {
  session_id: string;
  pending: boolean;
  hitl_type: string | null;
  display_name: string | null;
  message: string | null;
  data: any;
}

// HITL 决策请求
export interface HITLResolveRequest {
  action: 'approve' | 'revise';
  feedback?: string;
}

// 会话信息
export interface SessionInfo {
  id: string;
  user_id: string;
  project_id: string | null;
  title: string | null;
  status: string;
  current_stage: string;
  auto_mode: boolean;
  created_at: string | null;
  updated_at: string | null;
}

// WebSocket 消息
export interface WSMessage {
  type: string;
  session_id: string;
  timestamp: string;
  data: any;
}

// Agent 执行阶段
export type AgentStage =
  | 'init'
  | 'clarify'
  | 'compete'
  | 'decompose'
  | 'evaluate'
  | 'write'
  | 'hitl'
  | 'export'
  | 'done';

// 阶段展示名称
export const STAGE_DISPLAY_NAMES: Record<AgentStage, string> = {
  init: '初始化',
  clarify: '需求澄清',
  compete: '竞品分析',
  decompose: '功能拆解',
  evaluate: '技术评估',
  write: 'PRD 撰写',
  hitl: '人机回环',
  export: '导出',
  done: '已完成',
};
