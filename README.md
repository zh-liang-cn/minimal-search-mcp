# search-freehand-plugin

为 FreeHand 安装通用网页搜索/抓取 MCP 的 [Herdr](https://herdr.dev) 插件。
MCP 工具名为 `web_search` 与 `web_fetch`，内部按 provider 抽象调用后端搜索服务。

> **当前仅支持 `deepseek` 这一个 search provider**（DeepSeek 自研搜索引擎的
> [Search / Fetch 接口](https://api-docs.deepseek.com/zh-cn/guides/search/)），
> 架构预留了 provider 注册表，后续可扩展其他 provider。

## 包含的 MCP 工具

- `web_search(query, count=10, need_content=False, ori_question="")` — 搜索网页，
  支持 `site:` / `-site:` / `"精确短语"` / `lang:` / `after:` / `before:` 语法。
- `web_fetch(url, max_chars=20000)` — 抓取单个网页正文，以 Markdown 返回。

## 安装与卸载

要求：本机已安装 `herdr`、`freehand`、`uv`/`uvx`（含 Python 3.10+）。

```bash
# 方式一：本地开发链接
herdr plugin link /path/to/search-freehand-plugin

# 方式二：从 GitHub 安装
herdr plugin install <owner>/search-freehand-plugin --yes

# 安装/卸载 MCP 到 FreeHand
herdr plugin action invoke search.install
herdr plugin action invoke search.status
herdr plugin action invoke search.remove
```

也可通过 Herdr 的 action UI 执行 `Install web search into FreeHand` 等动作。
`install` 会把当前插件目录通过 `uvx --from <插件目录> search-freehand-mcp` 注册进
FreeHand（MCP server 名为 `search`），同时清理旧的 `ds-search-mcp` 注册项。

## 配置 API Key（DeepSeek）

二选一（**不要**把 key 提交到仓库）：

1. 文件（推荐，开机/多会话都生效）：

   ```bash
   mkdir -p ~/.config/deepseek && chmod 700 ~/.config/deepseek
   echo 'sk-你的key' > ~/.config/deepseek/api_key && chmod 600 ~/.config/deepseek/api_key
   ```

2. 环境变量 `DEEPSEEK_API_KEY`：需保证 FreeHand 主进程能看到该变量（MCP 子进程会继承）。

Provider 切换环境变量为 `SEARCH_PROVIDER`（默认 `deepseek`，其他值会报「目前仅支持 deepseek」）。

安装后**新开 FreeHand 会话**即可让模型使用 `web_search` / `web_fetch`（工具列表在会话启动时下发）。

## Uninstall

```bash
herdr plugin action invoke search.remove
herdr plugin unlink search    # 或 herdr plugin uninstall search
```
