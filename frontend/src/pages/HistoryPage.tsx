// 历史记录页面
import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { History, FileText, Calendar, ChevronRight, Loader2 } from 'lucide-react';
import { useSessionStore } from '../store/sessionStore';
import { STAGE_DISPLAY_NAMES } from '../types';

const USER_ID = 'default-user';

export const HistoryPage: React.FC = () => {
  const navigate = useNavigate();
  const { sessions, fetchSessions, loading } = useSessionStore();
  const [selectedId, setSelectedId] = useState<string | null>(null);

  useEffect(() => {
    fetchSessions(USER_ID);
  }, []);

  const handleSelect = (sessionId: string) => {
    setSelectedId(sessionId);
    useSessionStore.getState().setCurrentSession(sessionId);
    navigate('/chat');
  };

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return '-';
    return new Date(dateStr).toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  return (
    <div className="h-full overflow-y-auto p-6">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center gap-3 mb-6">
          <History className="w-6 h-6 text-slate-600" />
          <h1 className="text-2xl font-bold text-slate-800">历史会话</h1>
          <span className="text-sm text-slate-400">共 {sessions.length} 条</span>
        </div>

        {loading && (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-8 h-8 text-indigo-600 animate-spin" />
          </div>
        )}

        {!loading && sessions.length === 0 && (
          <div className="text-center py-16 text-slate-400">
            <FileText className="w-16 h-16 mx-auto mb-4 text-slate-300" />
            <p className="text-lg">暂无历史会话</p>
            <p className="text-sm mt-2">开始新的对话生成你的第一份 PRD</p>
          </div>
        )}

        <div className="space-y-3">
          {sessions.map((session) => (
            <div
              key={session.id}
              onClick={() => handleSelect(session.id)}
              className={`bg-white border rounded-lg p-4 cursor-pointer hover:border-indigo-300 hover:shadow-sm transition-all ${
                selectedId === session.id ? 'border-indigo-500 ring-1 ring-indigo-500' : 'border-slate-200'
              }`}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <h3 className="font-medium text-slate-800 truncate">
                    {session.title || '未命名会话'}
                  </h3>
                  <div className="flex items-center gap-4 mt-2 text-sm text-slate-500">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-3.5 h-3.5" />
                      {formatDate(session.created_at)}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded text-xs ${
                        session.status === 'completed'
                          ? 'bg-green-100 text-green-700'
                          : session.status === 'failed'
                          ? 'bg-red-100 text-red-700'
                          : 'bg-amber-100 text-amber-700'
                      }`}
                    >
                      {session.status === 'completed'
                        ? '已完成'
                        : session.status === 'failed'
                        ? '失败'
                        : '进行中'}
                    </span>
                    <span className="text-slate-400">
                      {STAGE_DISPLAY_NAMES[session.current_stage as keyof typeof STAGE_DISPLAY_NAMES] ||
                        session.current_stage}
                    </span>
                  </div>
                </div>
                <ChevronRight className="w-5 h-5 text-slate-400 flex-shrink-0 ml-4" />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
