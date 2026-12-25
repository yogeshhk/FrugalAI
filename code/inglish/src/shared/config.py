"""The model and audio choices, read from `config.yaml` in code/inglish (or the file named by INGLISH_CONFIG).

A missing file or key falls back to the defaults below. FRUGALAI_LLM_URL and FRUGALAI_CHAT_MODEL win over the file.
The model itself is built by `frugalai_common.chat.make_chat`.
"""

import os
import sys
from pathlib import Path
from typing import Optional

import yaml

ROOT = Path(__file__).resolve().parents[2]                      # code/inglish
_COMMON = str(ROOT.parent / "common")
if _COMMON not in sys.path:
    sys.path.insert(0, _COMMON)

from frugalai_common import models  # noqa: E402
from frugalai_common.chat import make_chat  # noqa: E402

DEFAULTS = {
    "llm": {"kind": "http", "model": "qwen/qwen3-1.7b", "url": "http://localhost:1234/v1", "gguf": "",
            "n_ctx": 8192, "max_tokens": 4096},
    "audio": {"online_tts": False},
}


def load_settings(path=None) -> dict:
    """The config file merged over the defaults, then the environment variables on top."""
    path = Path(path or os.environ.get("INGLISH_CONFIG") or ROOT / "config.yaml")
    data = (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.is_file() else {}
    settings = {part: {**DEFAULTS[part], **(data.get(part) or {})} for part in DEFAULTS}
    llm = models.apply(settings["llm"], "answering", ROOT)          # code/models.json
    llm["url"] = os.environ.get("FRUGALAI_LLM_URL") or llm["url"]
    llm["model"] = os.environ.get("FRUGALAI_CHAT_MODEL") or llm["model"]
    if llm["gguf"] and not Path(llm["gguf"]).is_absolute():
        llm["gguf"] = str(ROOT / llm["gguf"])
    return settings


def make_llm(llm: Optional[dict] = None):
    """The chat model for an `llm` section (default: the one in the config file)."""
    return make_chat(llm or load_settings()["llm"])
