#!/usr/bin/env python3
"""Herdr plugin actions: install / status / remove web_search MCP into FreeHand."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent
SERVER_NAME = "search"
LEGACY_SERVER_NAME = "ds-search-mcp"
DEEPSEEK_KEY_FILE = Path.home() / ".config" / "deepseek" / "api_key"


def find_bin(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    fallback = Path.home() / ".local" / "bin" / name
    if fallback.is_file():
        return str(fallback)
    raise RuntimeError(f"找不到可执行文件 {name}（PATH 与 ~/.local/bin 均未找到）")


def run(cmd: list[str], timeout: int = 120) -> tuple[int, str, str]:
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def mcp_add_args() -> list[str]:
    uvx = find_bin("uvx")
    return [find_bin("freehand"), "mcp", "add", SERVER_NAME, "--", uvx, "--from", str(PLUGIN_ROOT), "search-freehand-mcp"]


def install() -> int:
    freehand = find_bin("freehand")
    # 清理本机早期实验注册名以及同名旧项，保证幂等
    for name in (LEGACY_SERVER_NAME, SERVER_NAME):
        run([freehand, "mcp", "remove", name])
    rc, out, err = run(mcp_add_args())
    print(out or err)
    if rc != 0:
        return rc
    print(
        f"已注册 MCP server '{SERVER_NAME}'（工具：web_search, web_fetch；当前 provider：deepseek）。\n"
        "新开 FreeHand 会话生效。\n"
        f"请确保 API key 已配置：环境变量 DEEPSEEK_API_KEY 或文件 {DEEPSEEK_KEY_FILE}。"
    )
    return 0


def status() -> int:
    freehand = find_bin("freehand")
    ok = True
    rc_list, out_list, err_list = run([freehand, "mcp", "list"])
    print(f"[freehand mcp list]\n{out_list or err_list}")

    rc_tools, out_tools, err_tools = run(
        [freehand, "mcp", "tools", SERVER_NAME], timeout=180
    )
    print(f"\n[mcp tools {SERVER_NAME}] rc={rc_tools}\n{out_tools or err_tools}")
    if rc_tools != 0 or "web_search" not in out_tools or "web_fetch" not in out_tools:
        ok = False

    key_env = bool(os.environ.get("DEEPSEEK_API_KEY", "").strip())
    key_file = DEEPSEEK_KEY_FILE.is_file()
    print(
        f"\nProvider: {os.environ.get('SEARCH_PROVIDER', 'deepseek')} (当前仅支持 deepseek)\n"
        f"DeepSeek key: env={'已设置' if key_env else '未设置'}, "
        f"file={DEEPSEEK_KEY_FILE} {'存在' if key_file else '不存在'}"
    )
    return 0 if ok else 1


def remove() -> int:
    freehand = find_bin("freehand")
    rc, out, err = run([freehand, "mcp", "remove", SERVER_NAME])
    print(out or err)
    return rc


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("install", "status", "remove"):
        sys.exit(f"usage: {sys.argv[0]} <install|status|remove>")
    try:
        sys.exit({"install": install, "status": status, "remove": remove}[sys.argv[1]]())
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
