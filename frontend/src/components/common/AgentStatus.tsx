// Agent 执行状态组件
import React from 'react';
import { CheckCircle2, Circle, Loader2, AlertCircle } from 'lucide-react';
import { STAGE_DISPLAY_NAMES, type AgentStage } from '../../types';

interface AgentStatusProps {
  currentStage: AgentStage | string;
  hitlPending?: boolean;
  error?: string | null;
}

const STAGES: AgentStage[] = [
  'init',
  'clarify',
  'compete',
  'decompose',
  'evaluate',
  'write',
  'export',
  'done',
];

export const AgentStatus: React.FC<AgentStatusProps> = ({
  currentStage,
  hitlPending = false,
  error = null,
}) => {
  const currentIndex = STAGES.indexOf(currentStage as AgentStage);

  return (
    <div className="bg-white border-b border-slate-200 p-3">
      <div className="flex items-center gap-1 overflow-x-auto">
        {STAGES.map((stage, idx) => {
          const isComplete = idx < currentIndex || currentStage === 'done';
          const isCurrent = idx === currentIndex && currentStage !== 'done';
          const isHITL = isCurrent && hitlPending;

          return (
            <React.Fragment key={stage}>
              <div className="flex items-center gap-1.5 flex-shrink-0">
                {isComplete ? (
                  <CheckCircle2 className="w-4 h-4 text-green-500" />
                ) : isCurrent ? (
                  isHITL ? (
                    <AlertCircle className="w-4 h-4 text-amber-500 animate-pulse" />
                  ) : (
                    <Loader2 className="w-4 h-4 text-indigo-600 animate-spin" />
                  )
                ) : (
                  <Circle className="w-4 h-4 text-slate-300" />
                )}
                <span
                  className={`text-xs whitespace-nowrap ${
                    isComplete
                      ? 'text-green-600'
                      : isCurrent
                      ? 'text-indigo-600 font-medium'
                      : 'text-slate-400'
                  }`}
                >
                  {STAGE_DISPLAY_NAMES[stage]}
                </span>
              </div>
              {idx < STAGES.length - 1 && (
                <div
                  className={`w-4 h-px flex-shrink-0 ${
                    isComplete ? 'bg-green-400' : 'bg-slate-200'
                  }`}
                />
              )}
            </React.Fragment>
          );
        })}
      </div>
      {error && (
        <div className="mt-2 text-xs text-red-600 bg-red-50 rounded px-2 py-1">
          错误: {error}
        </div>
      )}
    </div>
  );
};
