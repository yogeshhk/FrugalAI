"""The one core class. It reads a query with the chosen engine; safety and routing stay in plain code.

engine "rules" needs no model. engine "llm" asks a local model (see config.yaml) for the fields, falls back to the
rules when the reply cannot be read, and never lets the model switch the dose flag off.
"""

from pathlib import Path

import yaml

from . import rules
from .data import CROPS, TOPICS

ROOT = Path(__file__).resolve().parent.parent

SYSTEM = (
    "You read one farmer's query in Marathi or Hindi. Reply with JSON only: "
    '{"topic": one of ' + ", ".join(TOPICS) + ', "crop": one of ' + ", ".join(CROPS) + " or null, "
    '"urgent": true or false, "asks_dose": true or false}. asks_dose is true when the farmer asks how much of a '
    "chemical or fertiliser to use. Do not answer the query."
)

SCHEMA = {
    "type": "object",
    "properties": {
        "topic": {"type": "string", "enum": TOPICS},
        "crop": {"type": ["string", "null"]},
        "urgent": {"type": "boolean"},
        "asks_dose": {"type": "boolean"},
    },
    "required": ["topic", "crop", "urgent", "asks_dose"],
}


def load_settings(path: Path = ROOT / "config.yaml") -> dict:
    """The config file as a dict; a missing file or key falls back to the defaults."""
    defaults = {"engine": "rules",
                "llm": {"kind": "fake", "model": "qwen/qwen3-1.7b", "url": "http://localhost:1234/v1", "gguf": ""}}
    data = (yaml.safe_load(Path(path).read_text(encoding="utf-8")) if Path(path).is_file() else None) or {}
    return {**defaults, **data, "llm": {**defaults["llm"], **(data.get("llm") or {})}}


class QueryReader:
    def __init__(self, settings: dict = None, llm=None):
        self.settings = settings or load_settings()
        self._llm = llm

    def llm(self):
        if self._llm is None:
            from frugalai_common.chat import make_chat

            self._llm = make_chat(self.settings["llm"])
        return self._llm

    def read(self, text: str) -> dict:
        """{"topic", "crop", "urgent", "asks_dose", "source"}; source says who filled the fields."""
        if self.settings["engine"] == "llm":
            from frugalai_common.llm import parse_json

            got = parse_json(self.llm().chat(SYSTEM, text, schema=SCHEMA, max_tokens=300))
            if got and got.get("topic") in TOPICS:
                return {"topic": got["topic"], "crop": got.get("crop") if got.get("crop") in CROPS else None,
                        "urgent": got.get("urgent") is True,
                        "asks_dose": got.get("asks_dose") is True or rules.asks_dose(text), "source": "llm"}
        return {**rules.parse(text), "source": "rules"}

    def next_step(self, fields: dict) -> str:
        """Where the query goes. No advice is written here or by any model."""
        if fields["asks_dose"]:
            return "refer to the agriculture officer: no dose is given"
        if fields["urgent"]:
            return "call back first"
        if fields["topic"] == "other":
            return "ask what the farmer needs"
        return "search the official documents for " + fields["topic"]
