"""The one core class. It reads a query with the chosen engine; safety and routing stay in plain code.

engine "rules" needs no model. engine "llm" asks a local model (see config.yaml) for the fields, falls back to the
rules when the reply cannot be read, and never lets the model switch the dose flag off.
"""

from pathlib import Path

import yaml

from . import retrieve, rules
from .data import CROPS, TOPICS

ROOT = Path(__file__).resolve().parent.parent

# Chosen on a sample of the train split, never on the test splits.
SYSTEM = (
    "You label one farmer's message in Marathi or Hindi. Do not answer it. Reply with JSON only, with these keys.\n"
    '"topic": one of ' + ", ".join(TOPICS) + ". pest covers insects and disease; other covers greetings, thanks and "
    "questions about the call itself.\n"
    '"crop": one of ' + ", ".join(CROPS) + ", or null when no crop is named.\n"
    '"urgent": almost always false. true only when the crop is being destroyed or is drying up right now, or the '
    "farmer asks for immediate help. An ordinary question is false, even about pests or disease.\n"
    '"asks_dose": almost always false. true only when the farmer asks what quantity of a pesticide or fertiliser to '
    "use (how many ml, grams or kilos). Asking which one to use, when to water, or a price is false.\n"
    "Examples:\n"
    'वांग्याचे पान कुरतडलेले दिसते, काय असेल? -> {"topic":"pest","crop":null,"urgent":false,"asks_dose":false}\n'
    'सगळे शेत करपून चालले आहे, ताबडतोब कोणीतरी या. -> {"topic":"pest","crop":null,"urgent":true,"asks_dose":false}\n'
    'पंपाच्या एका टाकीत औषध किती ग्रॅम घालू? -> {"topic":"pest","crop":null,"urgent":false,"asks_dose":true}\n'
    'गोदामात माल ठेवण्याचे भाडे किती आहे? -> {"topic":"price","crop":null,"urgent":false,"asks_dose":false}\n'
    'कौन सा बीज अच्छा रहेगा? -> {"topic":"other","crop":null,"urgent":false,"asks_dose":false}'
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
    defaults = {"engine": "rules", "crop_from": "model",
                "llm": {"kind": "fake", "model": "qwen/qwen3-1.7b", "url": "http://localhost:1234/v1", "gguf": ""}}
    data = (yaml.safe_load(Path(path).read_text(encoding="utf-8")) if Path(path).is_file() else None) or {}
    return {**defaults, **data, "llm": {**defaults["llm"], **(data.get("llm") or {})}}


class QueryReader:
    def __init__(self, settings: dict = None, llm=None):
        self.settings = settings or load_settings()
        self._llm = llm

    def llm(self):
        if self._llm is None and self.settings["llm"].get("kind") == "lora":
            from .train import LoraChat

            self._llm = LoraChat(self.settings["llm"]["model"])
        if self._llm is None:
            from frugalai_common import models
            from frugalai_common.chat import make_chat

            models.apply(self.settings["llm"], "answering", Path(__file__).resolve().parents[1])   # code/models.json

            self._llm = make_chat(self.settings["llm"])
        return self._llm

    def read(self, text: str) -> dict:
        """{"topic", "crop", "urgent", "asks_dose", "source"}; source says who filled the fields."""
        if self.settings["engine"] == "llm":
            from frugalai_common.llm import parse_json

            got = parse_json(self.llm().chat(SYSTEM, text, schema=SCHEMA, max_tokens=300))
            if got and got.get("topic") in TOPICS:
                crop = got.get("crop") if got.get("crop") in CROPS else None
                if self.settings.get("crop_from") == "words":
                    # A tuned model names a crop from its training rows when it meets a new one; the word list does not.
                    crop = rules.find_crop(text)
                return {"topic": got["topic"], "crop": crop,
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

    def passage(self, text: str, fields: dict):
        """A passage of the local documents, only for queries that are neither dose questions, urgent nor other."""
        if fields["asks_dose"] or fields["urgent"] or fields["topic"] == "other":
            return None
        return retrieve.search(text, retrieve.load())
