"""search-freehand-mcp CLI：默认启动 stdio MCP server，也可自安装到 FreeHand。

用法:
  search-freehand-mcp            # 启动 MCP server (stdio)
  search-freehand-mcp install    # 注册为 FreeHand 的 MCP（server 名 search）
  search-freehand-mcp remove     # 从 FreeHand 移除注册
  search-freehand-mcp status     # 检查注册与工具可用性
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

SERVER_NAME = "search"
LEGACY_NAMES = ("ds-search-mcp",)


def _find_bin(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    fallback = Path.home() / ".local" / "bin" / name
    if fallback.is_file():
        return str(fallback)
    raise RuntimeError(f"找不到 {name}（PATH 与 ~/.local/bin 均未找到）")


def _run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def _self_command() -> list[str]:
    # 优先用 PATH 上已安装的 console script，避免每次会话启动走 uv 解析
    found = shutil.which("search-freehand-mcp")
    if found:
        return [found]
    exe = Path(sys.argv[0]).resolve()
    if exe.is_file() and exe.name == "search-freehand-mcp":
        return [str(exe)]
    # 回退：uv run 当前包根目录
    root = Path(__file__).resolve().parents[2]
    if (root / "pyproject.toml").is_file():
        return [_find_bin("uv"), "run", "--project", str(root), "search-freehand-mcp"]
    return [sys.executable, "-m", "search_freehand.server"]


def install() -> int:
    freehand = _find_bin("freehand")
    for name in (*LEGACY_NAMES, SERVER_NAME):
        _run([freehand, "mcp", "remove", name])
    cmd = [freehand, "mcp", "add", SERVER_NAME, "--", *_self_command()]
    p = _run(cmd)
    print((p.stdout + p.stderr).strip())
    if p.returncode != 0:
        return p.returncode
    print(
        f"\n已安装 MCP server '{SERVER_NAME}'（工具：web_search, web_fetch；"
        "当前 provider：deepseek）。新开 FreeHand 会话生效。\n"
        "请配置 API key：环境变量 DEEPSEEK_API_KEY 或文件 "
        "~/.config/deepseek/api_key（chmod 600）。"
    )
    return 0


def remove() -> int:
    p = _run([_find_bin("freehand"), "mcp", "remove", SERVER_NAME])
    print((p.stdout + p.stderr).strip())
    return p.returncode


def status() -> int:
    freehand = _find_bin("freehand")
    out = _run([freehand, "mcp", "list"])
    print(out.stdout.strip())
    p = _run([freehand, "mcp", "tools", SERVER_NAME], timeout=180)
    print((p.stdout + p.stderr).strip())
    key_file = Path.home() / ".config" / "deepseek" / "api_key"
    key_ok = bool(os.environ.get("DEEPSEEK_API_KEY", "").strip()) or key_file.is_file()
    print(f"DeepSeek API key: {'已配置' if key_ok else '未配置'}")
    ok = p.returncode == 0 and "web_search" in p.stdout and "web_fetch" in p.stdout
    return 0 if ok else 1


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        print(__doc__)
        return
    if args and args[0] in ("install", "remove", "status"):
        sys.exit({"install": install, "remove": remove, "status": status}[args[0]]())
    # 无参数时启动标准 MCP stdio server
    from search_freehand.server import main as serve
    serve()


if __name__ == "__main__":
    main()
