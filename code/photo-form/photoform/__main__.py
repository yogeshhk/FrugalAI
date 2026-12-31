"""From code/photo-form:  python -m photoform PHOTO --form bill [--use-model]

Reads the printed text, fills what it can, then asks (in Marathi) for what is missing or unclear.
"""

import argparse
import sys

from . import core
from frugalai_common import models, ocr
from frugalai_common.chat import make_chat
from voiceform.dialogue import CANCELLED, DONE, MANUAL, Dialogue


def main():
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="photoform", description=__doc__)
    ap.add_argument("photo")
    ap.add_argument("--form", default="bill", choices=sorted(core.forms()))
    ap.add_argument("--lang", default="mr+en", help="what is printed on the page")
    ap.add_argument("--use-model", action="store_true", help="ask the `answering` model for what code missed")
    args = ap.parse_args()

    form = core.forms()[args.form]
    lines = ocr.read_lines(args.photo, args.lang)
    print("Read from the picture:")
    for line in lines:
        print("  %3.0f  %s" % (line.confidence, line.text))
    record = core.extract(form, lines)
    if args.use_model:
        llm = make_chat(models.role("answering", core.ROOT))
        if llm.available():
            record = core.fill_gaps(form, record, llm)
        else:
            print("The answering model is not being served; going on without it.")
    talk = Dialogue(form, record)
    print(talk.start())
    while talk.state not in (DONE, CANCELLED, MANUAL):
        try:
            said = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\nथांबले.")
            return
        print(talk.answer(said))
    if talk.state == DONE:
        print(talk.record.to_json())


if __name__ == "__main__":
    main()
