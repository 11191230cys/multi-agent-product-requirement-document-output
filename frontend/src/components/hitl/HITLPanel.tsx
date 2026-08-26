// HITL 人工干预面板
import React, { useState } from 'react';
import { Hand, Check, X, Loader2 } from 'lucide-react';
import type { HITLStatus } from '../../types';
import * as hitlApi from '../../api/hitl';

interface HITLPanelProps {
  sessionId: string;
  hitlStatus: HITLStatus | null;
  onResolved: () => void;
}

export const HITLPanel: React.FC<HITLPanelProps> = ({
  sessionId,
  hitlStatus,
  onResolved,
}) => {
  const [feedback, setFeedback] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);

  if (!hitlStatus?.pending) return null;

  const handleApprove = async () => {
    setIsSubmitting(true);
    try {
      await hitlApi.resolveHITL(sessionId, { action: 'approve' });
      onResolved();
    } catch (error) {
      console.error('HITL approve failed:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleRevise = async () => {
    if (!feedback.trim()) return;
    setIsSubmitting(true);
    try {
      await hitlApi.resolveHITL(sessionId, {
        action: 'revise',
        feedback: feedback.trim(),
      });
      setFeedback('');
      setShowFeedback(false);
      onResolved();
    } catch (error) {
      console.error('HITL revise failed:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="bg-amber-50 border-b border-amber-200 p-4">
      <div className="flex items-start gap-3">
        <div className="flex-shrink-0 w-10 h-10 bg-amber-100 rounded-full flex items-center justify-center">
          <Hand className="w-5 h-5 text-amber-600" />
        </div>
        <div className="flex-1">
          <h3 className="font-medium text-amber-900">
            {hitlStatus.display_name || '需要人工确认'}
          </h3>
          <p className="text-sm text-amber-700 mt-1">
            {hitlStatus.message || '请确认当前阶段的产出结果'}
          </p>

          {hitlStatus.data && (
            <div className="mt-2 text-xs text-amber-600">
              {typeof hitlStatus.data === 'object' ? (
                <span>已生成产出数据，可在右侧面板查看详情</span>
              ) : (
                <span className="line-clamp-2">{String(hitlStatus.data)}</span>
              )}
            </div>
          )}

          <div className="flex gap-2 mt-3">
            <button
              onClick={handleApprove}
              disabled={isSubmitting}
              className="flex items-center gap-1.5 px-4 py-2 bg-green-600 text-white text-sm rounded-lg hover:bg-green-700 disabled:opacity-50 transition-colors"
            >
              {isSubmitting ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Check className="w-4 h-4" />
              )}
              确认通过
            </button>
            <button
              onClick={() => setShowFeedback(!showFeedback)}
              disabled={isSubmitting}
              className="flex items-center gap-1.5 px-4 py-2 bg-white border border-amber-300 text-amber-700 text-sm rounded-lg hover:bg-amber-100 disabled:opacity-50 transition-colors"
            >
              <X className="w-4 h-4" />
              要求修改
            </button>
          </div>

          {showFeedback && (
            <div className="mt-3">
              <textarea
                value={feedback}
                onChange={(e) => setFeedback(e.target.value)}
                placeholder="请输入修改意见..."
                rows={3}
                className="w-full border border-amber-300 rounded-lg p-2 text-sm focus:outline-none focus:ring-2 focus:ring-amber-500"
              />
              <button
                onClick={handleRevise}
                disabled={isSubmitting || !feedback.trim()}
                className="mt-2 px-4 py-2 bg-amber-600 text-white text-sm rounded-lg hover:bg-amber-700 disabled:opacity-50 transition-colors"
              >
                提交修改意见
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
