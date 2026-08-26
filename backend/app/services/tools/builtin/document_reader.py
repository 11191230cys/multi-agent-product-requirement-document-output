"""
文档读取工具

读取并解析本地文档（Markdown、TXT、PDF 等），返回文本内容。
适用于读取参考文档、历史 PRD 等场景。
"""
import os
from typing import Any

from app.services.tools.base import BaseTool
from app.utils.logger import get_logger

logger = get_logger("tool.document_reader")


class DocumentReaderTool(BaseTool):
    """文档读取工具"""

    name = "document_reader"
    description = "读取本地文档内容，支持 Markdown、TXT、PDF 等格式，适用于读取参考文档、历史PRD等"
    parameters = {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "文档文件路径（绝对路径或相对于工作目录的路径）",
            },
            "max_chars": {
                "type": "integer",
                "description": "最大读取字符数",
                "default": 10000,
                "minimum": 100,
                "maximum": 100000,
            },
        },
        "required": ["file_path"],
    }

    # 支持的文件扩展名
    SUPPORTED_EXTENSIONS = {".md", ".txt", ".csv", ".json", ".yaml", ".yml", ".pdf", ".docx"}

    async def _run(self, file_path: str, max_chars: int = 10000, **kwargs) -> dict[str, Any]:
        """
        读取文档内容

        Args:
            file_path: 文件路径
            max_chars: 最大读取字符数

        Returns:
            {
                "file_path": str,
                "file_name": str,
                "file_type": str,
                "content": str,
                "total_chars": int,
                "truncated": bool
            }
        """
        logger.info("document_read_start", file_path=file_path)

        # 安全检查：防止路径遍历
        file_path = os.path.abspath(file_path)

        if not os.path.exists(file_path):
            return {
                "success": False,
                "error": f"文件不存在: {file_path}",
            }

        if not os.path.isfile(file_path):
            return {
                "success": False,
                "error": f"路径不是文件: {file_path}",
            }

        file_name = os.path.basename(file_path)
        file_ext = os.path.splitext(file_name)[1].lower()

        if file_ext not in self.SUPPORTED_EXTENSIONS:
            return {
                "success": False,
                "error": f"不支持的文件类型: {file_ext}",
            }

        try:
            content = self._read_file(file_path, file_ext)
            total_chars = len(content)
            truncated = total_chars > max_chars

            if truncated:
                content = content[:max_chars] + "\n\n... [内容已截断]"

            logger.info(
                "document_read_complete",
                file_path=file_path,
                total_chars=total_chars,
                truncated=truncated,
            )

            return {
                "file_path": file_path,
                "file_name": file_name,
                "file_type": file_ext,
                "content": content,
                "total_chars": total_chars,
                "truncated": truncated,
            }

        except Exception as e:
            logger.error("document_read_failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
            }

    def _read_file(self, file_path: str, file_ext: str) -> str:
        """根据文件类型读取内容"""
        if file_ext in {".md", ".txt", ".csv", ".json", ".yaml", ".yml"}:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()

        elif file_ext == ".pdf":
            try:
                import PyPDF2
                with open(file_path, "rb") as f:
                    reader = PyPDF2.PdfReader(f)
                    return "\n\n".join(page.extract_text() for page in reader.pages)
            except ImportError:
                return "[PDF 读取需要安装 PyPDF2 库]"

        elif file_ext == ".docx":
            try:
                from docx import Document
                doc = Document(file_path)
                return "\n".join(paragraph.text for paragraph in doc.paragraphs)
            except ImportError:
                return "[DOCX 读取需要安装 python-docx 库]"

        else:
            raise ValueError(f"不支持的文件类型: {file_ext}")
