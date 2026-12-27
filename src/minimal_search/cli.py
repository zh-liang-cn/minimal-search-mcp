"""minimal-search-mcp CLI：默认启动 stdio MCP server，也可注册到各 MCP 客户端。

用法:
  minimal-search-mcp                           # 启动 MCP server (stdio)
  minimal-search-mcp install [--client X]...    # 注册到客户端（默认全部已安装客户端）
  minimal-search-mcp remove [--client X]...     # 从客户端移除
  minimal-search-mcp status [--client X]...     # 检查注册与工具可用性

--client 可选值: freehand, codex, pi, claude（可重复或用逗号分隔，默认自动检测本机已装的）
其他 MCP 客户端（Cursor、VS Code 等）用标准 stdio 配置指向 minimal-search-mcp 即可。
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

SERVER_NAME = "minimal-search"
LEGACY_NAMES = ("ds-search-mcp", "search")
CLIENT_NAMES = ("freehand", "codex", "pi", "claude")


def _find_bin(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    fallback = Path.home() / ".local" / "bin" / name
    if fallback.is_file():
        return str(fallback)
    raise RuntimeError(f"找不到可执行文件 {name}（不在 PATH 或 ~/.local/bin）")


def _run(cmd: list[str], timeout: int = 120) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def _parse_clients(argv: list[str]) -> tuple[list[str] | None, list[str]]:
    clients: list[str] = []
    rest = list(argv)
    i = 0
    while i < len(rest):
        if rest[i] == "--client" and i + 1 < len(rest):
            clients.extend(c.strip() for c in rest[i + 1].split(",") if c.strip())
            del rest[i : i + 2]
        else:
            i += 1
    bad = [c for c in clients if c not in CLIENT_NAMES]
    if bad:
        raise SystemExit(f"不支持的客户端 {bad}；可选: {', '.join(CLIENT_NAMES)}")
    if not clients:
        detected = []
        for name in CLIENT_NAMES:
            try:
                _find_bin(name)
                detected.append(name)
            except RuntimeError:
                pass
        clients = detected or ["freehand"]
    # 去重保序
    seen: list[str] = []
    for c in clients:
        if c not in seen:
            seen.append(c)
    return clients, rest


def _self_command() -> list[str]:
    found = shutil.which("minimal-search-mcp")
    if found:
        return [found]
    exe = Path(sys.argv[0]).resolve()
    if exe.is_file() and exe.name == "minimal-search-mcp":
        return [str(exe)]
    root = Path(__file__).resolve().parents[2]
    if (root / "pyproject.toml").is_file():
        return [_find_bin("uv"), "run", "--project", str(root), "minimal-search-mcp"]
    return [sys.executable, "-m", "minimal_search.server"]


def _add_cmd(client: str) -> list[str]:
    cmd = [_find_bin(client), "mcp", "add"]
    if client == "claude":
        cmd += ["-s", "user"]
    return cmd + [SERVER_NAME, "--", *_self_command()]


def _remove_cmd(client: str) -> list[str]:
    cmd = [_find_bin(client), "mcp", "remove"]
    if client == "claude":
        cmd += ["-s", "user"]
    return cmd + [SERVER_NAME]


def install(clients: list[str]) -> int:
    rc = 0
    self_cmd = _self_command()
    for client in clients:
        for name in (*LEGACY_NAMES, SERVER_NAME):
            _run(_remove_cmd(client))
        p = _run(_add_cmd(client))
        print(f"[{client}] {(p.stdout + p.stderr).strip()}")
        if p.returncode != 0:
            rc = p.returncode
    if rc == 0:
        print(
            f"\n已安装 MCP server '{SERVER_NAME}'（工具：web_search, web_fetch；"
            f"启动命令：{' '.join(self_cmd)}；当前 provider：deepseek）。\n"
            "请配置 API key：环境变量 DEEPSEEK_API_KEY 或文件 "
            "~/.config/deepseek/api_key（chmod 600）。新开会话生效。"
        )
    return rc


def remove(clients: list[str]) -> int:
    rc = 0
    for client in clients:
        p = _run(_remove_cmd(client))
        print(f"[{client}] {(p.stdout + p.stderr).strip()}")
        if p.returncode != 0:
            rc = p.returncode
    return rc


def status(clients: list[str]) -> int:
    rc = 0
    for client in clients:
        p = _run([_find_bin(client), "mcp", "list"], timeout=180)
        text = (p.stdout + p.stderr).strip()
        print(f"[{client} mcp list]\n{text}")
        if p.returncode != 0 or SERVER_NAME not in text:
            rc = 1
    key_ok = bool(__import__("os").environ.get("DEEPSEEK_API_KEY", "").strip()) or (
        Path.home() / ".config" / "deepseek" / "api_key"
    ).is_file()
    print(f"\nDeepSeek API key: {'已配置' if key_ok else '未配置'}")
    return rc


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        print(__doc__)
        return
    if args and args[0] in ("install", "remove", "status"):
        clients, _ = _parse_clients(args[1:])
        sys.exit(
            {"install": install, "remove": remove, "status": status}[args[0]](clients)
        )
    from minimal_search.server import main as serve

    serve()


if __name__ == "__main__":
    main()
