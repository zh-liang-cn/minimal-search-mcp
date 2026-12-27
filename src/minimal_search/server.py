"""通用 web_search / web_fetch MCP server（stdio）。

默认使用 provider = deepseek（目前唯一支持的 provider），可用环境变量 SEARCH_PROVIDER 切换。
"""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from minimal_search.providers import get_provider

mcp = FastMCP("minimal-search")


@mcp.tool()
def web_search(
    query: str,
    count: int = 10,
    need_content: bool = False,
    ori_question: str = "",
) -> str:
    """搜索网页，返回标题、URL、日期、摘要等结果列表。支持 site: / -site: / "精确短语" / lang: / after: / before: 等搜索语法。

    Args:
        query: 搜索词，支持上述搜索操作符。
        count: 返回条数 1-50，默认 10。
        need_content: 是否同时抓取每个结果的网页正文（较慢，正文会截断）。
        ori_question: 触发搜索的用户原始问题，有助于理解搜索意图。
    """
    return get_provider().search(
        query=query,
        count=count,
        need_content=need_content,
        ori_question=ori_question,
    )


@mcp.tool()
def web_fetch(url: str, max_chars: int = 20000) -> str:
    """抓取单个网页正文，以 Markdown 返回。适合读完搜索结果后的深度阅读。

    Args:
        url: 要抓取的 HTTP/HTTPS 地址。
        max_chars: 返回正文的最大字符数，防止撑爆上下文，默认 20000。
    """
    return get_provider().fetch(url=url, max_chars=max_chars)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
