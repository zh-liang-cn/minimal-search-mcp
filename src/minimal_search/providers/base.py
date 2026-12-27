from __future__ import annotations

from abc import ABC, abstractmethod


class SearchProvider(ABC):
    """网页搜索/抓取 provider 接口。实现方负责自己的 API key 读取。"""

    name: str

    @abstractmethod
    def search(
        self,
        query: str,
        count: int = 10,
        need_content: bool = False,
        ori_question: str = "",
    ) -> str:
        """搜索网页，返回适合模型阅读的文本。"""

    @abstractmethod
    def fetch(self, url: str, max_chars: int = 20000) -> str:
        """抓取单个网页正文，返回 Markdown 文本。"""
