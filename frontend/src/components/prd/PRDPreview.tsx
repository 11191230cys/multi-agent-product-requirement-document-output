// PRD 预览组件
import React, { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { FileText, Download, Copy, Check, Loader2 } from 'lucide-react';
import * as prdApi from '../../api/prd';

interface PRDPreviewProps {
  sessionId: string | null;
  prdContent: string | null;
  isFinal?: boolean;
}

export const PRDPreview: React.FC<PRDPreviewProps> = ({
  sessionId,
  prdContent,
  isFinal = false,
}) => {
  const [copied, setCopied] = useState(false);
  const [exporting, setExporting] = useState(false);

  const handleCopy = async () => {
    if (!prdContent) return;
    await navigator.clipboard.writeText(prdContent);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleExport = async () => {
    if (!sessionId) return;
    setExporting(true);
    try {
      const content = await prdApi.exportPRD(sessionId, 'markdown');
      const blob = new Blob([content], { type: 'text/markdown' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `PRD_${sessionId.slice(0, 8)}.md`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Export failed:', error);
    } finally {
      setExporting(false);
    }
  };

  if (!prdContent) {
    return (
      <div className="h-full flex flex-col items-center justify-center text-slate-400 p-8">
        <FileText className="w-16 h-16 mb-4 text-slate-300" />
        <p className="text-lg">PRD 文档预览</p>
        <p className="text-sm mt-2">Agent 执行完成后，PRD 文档将在此显示</p>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* 工具栏 */}
      <div className="flex items-center justify-between px-4 py-2 border-b border-slate-200 bg-white">
        <div className="flex items-center gap-2">
          <FileText className="w-4 h-4 text-slate-600" />
          <span className="text-sm font-medium text-slate-700">
            PRD 文档 {isFinal && <span className="text-green-600">(终稿)</span>}
          </span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={handleCopy}
            className="flex items-center gap-1 px-2 py-1 text-xs text-slate-600 hover:bg-slate-100 rounded transition-colors"
          >
            {copied ? <Check className="w-3 h-3 text-green-600" /> : <Copy className="w-3 h-3" />}
            {copied ? '已复制' : '复制'}
          </button>
          <button
            onClick={handleExport}
            disabled={exporting || !sessionId}
            className="flex items-center gap-1 px-2 py-1 text-xs text-slate-600 hover:bg-slate-100 rounded disabled:opacity-50 transition-colors"
          >
            {exporting ? <Loader2 className="w-3 h-3 animate-spin" /> : <Download className="w-3 h-3" />}
            导出
          </button>
        </div>
      </div>

      {/* 内容区 */}
      <div className="flex-1 overflow-y-auto p-6">
        <div className="max-w-3xl mx-auto prose prose-slate prose-headings:mt-6 prose-headings:mb-3 prose-h1:text-2xl prose-h2:text-xl prose-h3:text-lg prose-p:my-2 prose-li:my-1 prose-table:text-sm">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{prdContent}</ReactMarkdown>
        </div>
      </div>
    </div>
  );
};
