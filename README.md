# search-freehand-plugin

给 [FreeHand](https://github.com/microsoft/FreeHand) 提供网页搜索/抓取能力的独立插件包（MCP server，stdio）。
对外只暴露两个通用工具：**`web_search`** 和 **`web_fetch`**，内部通过 provider 接口对接后端搜索服务。

> **目前仅支持 `deepseek` 这一种 search provider**（DeepSeek 自研搜索引擎的
> [Search / Fetch 接口](https://api-docs.deepseek.com/zh-cn/guides/search/)）。
> 代码中已按 provider 注册表抽象（`src/search_freehand/providers/`），后续可扩展其他 provider。

## 工具

- `web_search(query, count=10, need_content=False, ori_question="")` — 搜索网页，返回标题、URL、日期、摘要列表。支持 `site:` / `-site:` / `"精确短语"` / `lang:` / `after:` / `before:` 搜索语法。
- `web_fetch(url, max_chars=20000)` — 抓取单个网页正文，以 Markdown 返回。

## 安装到 FreeHand

本包自带安装命令（包名 `search-freehand-mcp`），不需要任何外部插件框架：

```bash
# 方式一：从本地目录安装
pip install /path/to/search-freehand-plugin
search-freehand-mcp install

# 方式二：开发调试（自动把本地包写进 FreeHand 配置）
uv run --project /path/to/search-freehand-plugin search-freehand-mcp install

# 管理命令
search-freehand-mcp status    # 查看 FreeHand 中的注册与工具可用性
search-freehand-mcp remove    # 从 FreeHand 移除
```

不带参数直接运行 `search-freehand-mcp` 就是标准 MCP stdio server，也可以手动挂到任何支持 MCP 的客户端。

## 配置 API Key（DeepSeek）

二选一（**不要**把 key 提交进仓库）：

1. 写入文件（推荐）：

   ```bash
   mkdir -p ~/.config/deepseek && chmod 700 ~/.config/deepseek
   echo 'sk-你的key' > ~/.config/deepseek/api_key && chmod 600 ~/.config/deepseek/api_key
   ```

2. 环境变量 `DEEPSEEK_API_KEY`（需 FreeHand 主进程可见，MCP 子进程会继承）。

可选环境变量 `SEARCH_PROVIDER`：默认 `deepseek`，目前仅支持该值。

完成以上两步后，**新开一个 FreeHand 会话**即可让模型直接调用 `web_search` / `web_fetch`（MCP 工具列表在会话启动时下发给模型）。
