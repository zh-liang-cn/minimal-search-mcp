from __future__ import annotations

import os
from pathlib import Path

import requests

from .base import SearchProvider

API_BASE = "https://api.deepseek.com"
KEY_FILE = Path.home() / ".config" / "deepseek" / "api_key"


def _api_key() -> str:
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key and KEY_FILE.is_file():
        key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not key:
        raise RuntimeError(
            "缺少 DeepSeek API key：请 export DEEPSEEK_API_KEY，"
            f"或写入 {KEY_FILE}（chmod 600）"
        )
    return key


def _post(path: str, payload: dict) -> dict:
    resp = requests.post(
        f"{API_BASE}{path}",
        headers={
            "Authorization": f"Bearer {_api_key()}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )
    if resp.status_code != 200:
        raise RuntimeError(
            f"DeepSeek API {path} 返回 HTTP {resp.status_code}: {resp.text[:500]}"
        )
    return resp.json()


class DeepSeekProvider(SearchProvider):
    name = "deepseek"

    def search(
        self,
        query: str,
        count: int = 10,
        need_content: bool = False,
        ori_question: str = "",
    ) -> str:
        payload: dict = {"query": query, "count": count, "need_content": need_content}
        if ori_question:
            payload["ori_question"] = ori_question
        data = _post("/v1/tools/search", payload)

        results = data.get("results", [])
        if not results:
            return "搜索正常结束，但没有匹配结果。"

        lines: list[str] = [f"共 {len(results)} 条结果："]
        for i, r in enumerate(results, 1):
            date = r.get("date") or "日期未知"
            authority = r.get("authority", -1)
            lines.append(f"\n## {i}. {r.get('title', '')}")
            lines.append(f"URL: {r.get('url', '')}")
            lines.append(
                f"站点: {r.get('site_name') or ''} | 日期: {date} | 权威性: {authority}/4"
            )
            if r.get("summary"):
                lines.append(f"摘要: {r['summary']}")
            elif r.get("snippet"):
                lines.append(f"摘要: {r['snippet']}")
            if need_content and r.get("content"):
                content = r["content"]
                if len(content) > 2000:
                    content = content[:2000] + "\n...[正文已截断]"
                lines.append(f"正文:\n{content}")
        return "\n".join(lines)

    def fetch(self, url: str, max_chars: int = 20000) -> str:
        data = _post("/v1/tools/fetch", {"url": url})
        title = data.get("title", "")
        content = data.get("content", "")
        truncated = ""
        if len(content) > max_chars:
            content = content[:max_chars]
            truncated = (
                "\n\n...[正文已截断，可提高 max_chars 或用 web_search 定位相关内容]"
            )
        return f"# {title}\n\nURL: {url}\n\n{content}{truncated}"
