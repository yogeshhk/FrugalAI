"""Paths, model ids and defaults for the voice-to-form project.

The choices (speech model, language model and how it runs, route, sinks, folders) are read from `config.yaml`
next to this package, or from the file named by VOICEFORM_CONFIG. This module keeps the fixed facts: folders, and
for each downloadable model its id, revision, licence and hash.

Everything runs offline once `python -m voiceform download` has fetched the models. The only server the
pipeline may talk to is one on this machine (localhost), and the offline guard checks that nothing else is contacted.
"""

import os
from pathlib import Path

import yaml

from frugalai_common import models

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = Path(os.environ.get("VOICEFORM_CONFIG", ROOT / "config.yaml"))


def load_settings(path: Path = CONFIG_FILE) -> dict:
    """The config file as a dict. A missing file or key falls back to the defaults below."""
    defaults = {"asr": "indicconformer", "route": "direct", "sinks": ["form", "sqlite", "crm", "api"],
                "data_dir": "outbox", "models_dir": "models",
                "llm": {"kind": "http", "model": "qwen/qwen3-1.7b", "url": "http://localhost:1234/v1", "gguf": "",
                        "servers": {}, "per_lang": {}}}
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) if Path(path).is_file() else {}
    data = data or {}
    settings = {**defaults, **data}
    settings["llm"] = {**defaults["llm"], **(data.get("llm") or {})}
    return settings


def resolve(path) -> Path:
    """A folder or file from the config: relative paths are under code/voice-form."""
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


SETTINGS = load_settings()

FORMS_DIR = ROOT / "forms"
EVAL_DIR = ROOT / "eval"
SCRIPTS_DIR = EVAL_DIR / "scripts"
AUDIO_DIR = EVAL_DIR / "audio"          # your recordings, 16 kHz mono WAV, never committed
SMOKE_AUDIO_DIR = EVAL_DIR / "smoke_audio"  # machine voice for smoke runs only, never committed
RESULTS_DIR = ROOT / "results"
MODELS_DIR = resolve(SETTINGS["models_dir"])   # every model, as plain folders; gitignored except models/README.md
OUTBOX_DIR = resolve(SETTINGS["data_dir"])     # where the sinks write (local files only)
SINKS = tuple(SETTINGS["sinks"])
ASR_NAME = SETTINGS["asr"]
ROUTE = SETTINGS["route"]

_LLM = SETTINGS["llm"]
_ROLE = models.role("answering", ROOT)          # code/models.json
if _LLM["kind"] == "http" and _ROLE:
    if _ROLE.get("model", _LLM["model"]) != _LLM["model"]:
        _LLM["per_lang"] = {}                   # another model was chosen: use it for every language
    if _ROLE.get("url", _LLM["url"]) != _LLM["url"]:
        _LLM["servers"] = {**(_LLM["servers"] or {}), _ROLE.get("model", _LLM["model"]): _ROLE["url"]}
    _LLM = {**_LLM, **{k: v for k, v in _ROLE.items() if k != "url"}}
LLM_KIND = _LLM["kind"]
LLM_URL = os.environ.get("VOICEFORM_LLM_URL", _LLM["url"])
DHIR_MODEL = "dhir-2b"                  # the --alias used in code/dhir-server/README.md
DEFAULT_LLM = _LLM["model"]             # Qwen3 1.7B, the author's choice of 2026-10-26 (README, "Default model")
SERVERS = dict(_LLM["servers"] or {})   # models served somewhere other than LLM_URL
if os.environ.get("VOICEFORM_DHIR_URL"):
    SERVERS[DHIR_MODEL] = os.environ["VOICEFORM_DHIR_URL"]
DHIR_URL = SERVERS.get(DHIR_MODEL, "http://localhost:1236/v1")   # ZenteiQ's llama-server, not LM Studio
LLM_MODELS = [DEFAULT_LLM, "gemma-2-2b-it", DHIR_MODEL]
FORCED_MODEL = os.environ.get("VOICEFORM_MODEL")   # forces one model for every language, for example gemma-2-2b-it


def url_for(model: str) -> str:
    """A model listed under llm.servers comes from its own server (Dhir 2B: llama-server); every other from LLM_URL."""
    return SERVERS.get(model, LLM_URL)


def llm_settings(model: str = None) -> dict:
    """The config section for frugalai_common.chat.make_chat, for one model id."""
    model = model or DEFAULT_LLM
    return {"kind": LLM_KIND, "model": model, "url": url_for(model),
            "gguf": str(resolve(_LLM["gguf"])) if _LLM.get("gguf") else ""}


# The demo page's model per language (author's choice of 2026-11-19: Dhir 2B for Marathi, the most accurate on the script
# text). Any language not listed uses DEFAULT_LLM. The command line is unaffected: it uses --model, default Qwen.
PREFERRED_BY_LANG = dict(_LLM["per_lang"] or {})


def model_for_lang(lang: str, served=lambda model: True) -> str:
    """The model the page uses for a language: the preferred one when its server is running (`served(model)` says so),
    otherwise DEFAULT_LLM, so a machine without the custom llama-server still works."""
    preferred = PREFERRED_BY_LANG.get(lang, DEFAULT_LLM)
    return preferred if served(preferred) else DEFAULT_LLM

# Speech-to-text backends. "langs" is what the model was trained or fine-tuned for.
ASR_MODELS = {
    "vosk-small-hi": {
        "kind": "vosk", "langs": ["hi"], "size_note": "42 MB", "label": "Vosk small Hindi, on the CPU",
        "path": MODELS_DIR / "vosk-model-small-hi-0.22",
        "url": "https://alphacephei.com/vosk/models/vosk-model-small-hi-0.22.zip",
        "licence": "Apache-2.0",
        "sha256": "TO_PIN",   # the zip is not on disk; the first download prints the computed value to check and paste here
    },
    "whisper-base": {
        "kind": "whisper", "langs": ["hi", "mr"], "repo": "openai/whisper-base", "licence": "Apache-2.0",
        "label": "Whisper base (OpenAI), on the CPU",
        "revision": "e37978b90ca9030d5170a5c07aadb050351a65bb",
    },
    "whisper-small-mr": {
        "kind": "whisper", "langs": ["mr"], "repo": "vittai23/whisper-small-marathi", "licence": "Apache-2.0",
        "label": "Whisper small, Marathi fine-tune, on the CPU",
        "revision": "120caf0fc5b42644bb41055277b17b86d8811a1f",
    },
    "whisper-small-hi": {
        "kind": "whisper", "langs": ["hi"], "repo": "vasista22/whisper-hindi-small", "licence": "Apache-2.0",
        "label": "Whisper small, Hindi fine-tune, on the CPU",
        "revision": "fb4a24afc20c42906deed31c3689e4be31da41fe",
    },
    "indicconformer": {
        "kind": "indicconformer", "langs": ["hi", "mr"], "label": "IndicConformer 600M (AI4Bharat), on the CPU",
        "repo": "ai4bharat/indic-conformer-600m-multilingual", "licence": "MIT (gated, auto-approved)",
        "revision": "2a77d305038dfc502fd9464e7d028b90381976cb",
    },
}

# Machine voices used only to make smoke-test audio. CC BY-NC 4.0: never committed, never used for a reported
# accuracy number, never shipped in the demo.
TTS_MODELS = {"mr": "facebook/mms-tts-mar", "hi": "facebook/mms-tts-hin"}
TTS_REVISIONS = {"mr": "7af4a6db1df2eb20042d24cc7c180a492df1cc13", "hi": "1d83b223ec78e30b944f7d96bd117eb3d7023303"}

# Downloaded Python is run only if its SHA-256 matches. The model's own model_onnx.py is the one file of
# downloaded code that is executed; a changed upstream file is refused until the author reviews it and updates this.
CODE_SHA256 = {
    "indicconformer": {"model_onnx.py": "700f1897493f68fc522ce73dd7f91aa39b28fc20285d3d635e92de241b3910ae"},
}

LANG_NAMES = {"mr": "Marathi", "hi": "Hindi", "en": "English"}


def model_source(name: str, repo: str) -> str:
    """models/<name>, the only place models are loaded from (gitignored). Missing: say how to get it."""
    local = MODELS_DIR / name
    if not (local / "config.json").exists():
        raise FileNotFoundError(f"{local} is missing ({repo}); run: python -m voiceform download --only {name}")
    return str(local)


def verify_code_hash(name: str, folder: str, filename: str) -> None:
    """Refuse to run a downloaded Python file whose SHA-256 is not the reviewed one."""
    import hashlib

    expected = CODE_SHA256.get(name, {}).get(filename)
    if not expected:
        raise RuntimeError(f"no reviewed SHA-256 recorded for {name}/{filename}; refusing to run it")
    actual = hashlib.sha256((Path(folder) / filename).read_bytes()).hexdigest()
    if actual != expected:
        raise RuntimeError(f"{name}/{filename} has SHA-256 {actual}, expected {expected}; refusing to run it. "
                           "Review the file, then update CODE_SHA256 in config.py.")


def go_offline() -> None:
    """Tell the Hugging Face libraries never to touch the network. Called before any model is loaded."""
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
