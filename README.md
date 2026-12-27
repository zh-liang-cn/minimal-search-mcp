# minimal-search-mcp

通用网页搜索/抓取 MCP server（stdio），适用于 FreeHand、Codex、Claude Code、pi、Cursor、VS Code 等任意支持 MCP 的客户端。

对外只暴露两个通用工具：**`web_search`** 和 **`web_fetch`**，内部通过 provider 接口对接后端搜索服务。

> **目前仅支持 `deepseek` 这一种 search provider**（DeepSeek 自研搜索引擎的
> [Search / Fetch 接口](https://api-docs.deepseek.com/zh-cn/guides/search/)）。
> 代码中已按 provider 注册表抽象（`src/minimal_search/providers/`），后续可扩展其他 provider。

## 工具

- `web_search(query, count=10, need_content=False, ori_question="")` — 搜索网页，返回标题、URL、日期、摘要列表。支持 `site:` / `-site:` / `"精确短语"` / `lang:` / `after:` / `before:` 搜索语法。
- `web_fetch(url, max_chars=20000)` — 抓取单个网页正文，以 Markdown 返回。

## 安装到 MCP 客户端

自带多客户端安装命令（CLI 入口 `minimal-search-mcp`）：

```bash
# 先安装 Python 包：直接从 GitHub 安装
uv tool install git+https://github.com/zh-liang-cn/minimal-search-mcp.git
# 或不用 uv 的话：pip install git+https://github.com/zh-liang-cn/minimal-search-mcp.git
# 本地源码调试安装：pip install /path/to/minimal-search-mcp

# 默认自动检测并安装到本机所有已支持的客户端（freehand / codex / pi / claude）
minimal-search-mcp install

# 只装到指定客户端（可重复或逗号分隔）
minimal-search-mcp install --client freehand --client codex

# 查看各客户端状态 / 卸载
minimal-search-mcp status
minimal-search-mcp remove --client pi
```

不带参数直接运行 `minimal-search-mcp` 就是标准 MCP stdio server。Cursor / VS Code / 其他客户端手动在 `mcp.json` 里加：

```json
{
  "mcpServers": {
    "search": {
      "command": "/path/to/minimal-search-mcp"
    }
  }
}
```

## 配置 API Key（DeepSeek）

二选一（**不要**把 key 提交进仓库）：

1. 写入文件（推荐，所有客户端共用）：

   ```bash
   mkdir -p ~/.config/deepseek && chmod 700 ~/.config/deepseek
   echo 'sk-你的key' > ~/.config/deepseek/api_key && chmod 600 ~/.config/deepseek/api_key
   ```

2. 环境变量 `DEEPSEEK_API_KEY`（需客户端主进程可见，MCP 子进程会继承）。

可选环境变量 `SEARCH_PROVIDER`：默认 `deepseek`，目前仅支持该值。

配置完成后**新开客户端会话**即可使用 `web_search` / `web_fetch`（MCP 工具列表在会话启动时下发给模型）。
