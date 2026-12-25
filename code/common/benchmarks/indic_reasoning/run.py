"""Ask the `reasoning` model of models.json the same Marathi and Hindi questions and score the final answers.

From code/common, with a server running for that model:   python benchmarks/indic_reasoning/run.py --tag qwen3-1.7b
Scoring is mechanical: the expected number or word must be in the line that starts with उत्तर (else the last line).
"""

import argparse
import csv
import json
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from frugalai_common import models  # noqa: E402
from frugalai_common.chat import make_chat  # noqa: E402

SYSTEM = {"mr": "प्रश्न सोडवा. उत्तर मराठीत द्या. शेवटची ओळ 'उत्तर: ...' अशी लिहा.",
          "hi": "प्रश्न हल कीजिए. उत्तर हिंदी में दीजिए. आखिरी पंक्ति 'उत्तर: ...' लिखिए."}
_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")


def correct(reply: str, expected: str) -> bool:
    text = re.sub(r"(?s)<think>.*?(</think>|$)", "", reply).translate(_DIGITS).replace(",", "")
    lines = [line for line in text.strip().splitlines() if line.strip()]
    if not lines:
        return False
    final = next((line for line in reversed(lines) if "उत्तर" in line), lines[-1]).split("उत्तर")[-1]
    for want in expected.split("|"):
        if want.isdigit():
            numbers = re.findall(r"\d+(?:\.\d+)?", final.split("=")[-1])
            if numbers and want in (numbers[0], numbers[-1]):
                return True
        elif want in final:
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tag", required=True, help="name for the result file")
    ap.add_argument("--max-tokens", type=int, default=1200)
    args = ap.parse_args()
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    cfg = models.role("reasoning")
    chat = make_chat(cfg)
    out = HERE / "results" / ("%s.csv" % args.tag)
    out.parent.mkdir(exist_ok=True)
    rows = []
    for item in json.loads((HERE / "questions.json").read_text(encoding="utf-8")):
        began = time.perf_counter()
        try:
            reply = chat.chat(SYSTEM[item["id"][:2]], item["q"], max_tokens=args.max_tokens)
        except Exception as exc:                      # one failed call must not lose the run
            reply = "ERROR %s" % type(exc).__name__
        ok = correct(reply, item["a"])
        rows.append({"model": cfg["model"], "id": item["id"], "correct": int(ok),
                     "seconds": round(time.perf_counter() - began, 1), "reply_tail": " ".join(reply.split())[-160:]})
        with open(out, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print(item["id"], ok, rows[-1]["seconds"], flush=True)
    for lang in ("mr", "hi"):
        mine = [r for r in rows if r["id"].startswith(lang)]
        print("%s %s: %d of %d" % (args.tag, lang, sum(r["correct"] for r in mine), len(mine)))


if __name__ == "__main__":
    main()
