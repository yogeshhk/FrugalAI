"""Which model plays which role, from one JSON file. Roles: answering, reasoning, embedding.

The file is the first of: the one FRUGALAI_MODELS names, <project folder>/models.json, code/models.json. Each role is
{"model": id, "url": OpenAI-compatible server}; kind ("http" | "llama_cpp" | "fake") and gguf are optional. A role the
file sets wins over the project's config.yaml; a project's environment variables still win over both.
"""

import json
import os
from pathlib import Path
from typing import Optional

ROLES = ("answering", "reasoning", "embedding")
CODE_DIR = Path(__file__).resolve().parents[2]


def models_file(project_dir=None) -> Optional[Path]:
    named = os.environ.get("FRUGALAI_MODELS")
    if named:
        path = Path(named)
        if not path.is_file():
            raise FileNotFoundError("FRUGALAI_MODELS names no file: %s" % path)
        return path
    for folder in [Path(project_dir)] if project_dir else []:
        if (folder / "models.json").is_file():
            return folder / "models.json"
    shared = CODE_DIR / "models.json"
    return shared if shared.is_file() else None


def role(name: str, project_dir=None) -> dict:
    """The settings of one role, {} when no file sets it."""
    if name not in ROLES:
        raise ValueError("role must be one of %s, not %r" % (ROLES, name))
    path = models_file(project_dir)
    if path is None:
        return {}
    return dict(json.loads(path.read_text(encoding="utf-8")).get(name) or {})


def apply(section: dict, name: str, project_dir=None) -> dict:
    """A config section ({"model", "url", ...}) with the role's choices laid over it. A section that runs something
    other than a server (fake, llama_cpp, lora) is left alone unless the role names a kind itself."""
    chosen = role(name, project_dir)
    if section.get("kind", "http") == "http" or "kind" in chosen:
        section.update(chosen)
    return section
