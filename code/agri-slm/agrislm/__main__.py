"""Command line: python -m agrislm {data,eval,ask} ...   Run from agri-slm/."""

import argparse
import json
import sys
from pathlib import Path

from .core import QueryReader, load_settings
from .data import write_all
from .evaluate import evaluate

ROOT = Path(__file__).resolve().parent.parent


def say(text=""):
    """Print without crashing on consoles that cannot show every character."""
    enc = sys.stdout.encoding or "ascii"
    print(str(text).encode(enc, "replace").decode(enc), flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("data", help="write the synthetic queries into data/")
    e = sub.add_parser("eval", help="score an engine on the test splits")
    e.add_argument("--engine", choices=["rules", "llm"], default=None, help="default: config.yaml")
    a = sub.add_parser("ask", help="read one query")
    a.add_argument("text")
    sub.add_parser("train", help="LoRA fine-tune a small model on the train split (see requirements-train.txt)")
    args = parser.parse_args(argv)

    if args.cmd == "data":
        data = write_all(ROOT / "data")
        say("wrote " + ", ".join(f"{len(rows)} {name}" for name, rows in data.items()) + f" to {ROOT / 'data'}")
        return
    if args.cmd == "train":
        from .train import train

        say(json.dumps(train(log=say)))
        return
    settings = load_settings()
    if args.cmd == "eval":
        if args.engine:
            settings["engine"] = args.engine
        label = "rules" if settings["engine"] == "rules" else settings["llm"]["model"]
        name = label.replace("/", "-").replace(":", "-")
        for row in evaluate(QueryReader(settings), ROOT / "results" / f"{name}.csv", label):
            say(json.dumps(row))
        return
    reader = QueryReader(settings)
    fields = reader.read(args.text)
    say(json.dumps(fields))
    say(reader.next_step(fields))
    passage = reader.passage(args.text, fields)
    if passage:
        say(f"from {passage['file']}, {passage['title']}:")
        say(passage["text"])


if __name__ == "__main__":
    main()
