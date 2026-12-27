"""Search provider registry.

目前只支持 DeepSeek（provider 名 ``deepseek``），后续可在此注册新的 provider。
"""
from __future__ import annotations

import os

from .base import SearchProvider
from .deepseek import DeepSeekProvider

_REGISTRY: dict[str, type[SearchProvider]] = {
    "deepseek": DeepSeekProvider,
}


def get_provider() -> SearchProvider:
    name = os.environ.get("SEARCH_PROVIDER", "deepseek").strip().lower()
    cls = _REGISTRY.get(name)
    if cls is None:
        raise RuntimeError(
            f"不支持的 SEARCH_PROVIDER={name!r}；目前仅支持 deepseek。"
        )
    return cls()
