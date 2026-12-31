"""Draw made-up bills and forms into samples/, and (with --score) read them back with OCR and count correct fields.

Every name and number here is invented. The "script" sample uses a handwriting-style font: it is printed text, not
real handwriting.
"""

import argparse
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, features

from photoform import core

HERE = Path(__file__).resolve().parent
OUT = HERE / "samples"
FONTS = Path("C:/Windows/Fonts")

PAGES = {
    "bill_mr": ("bill", "mr+en", ["दुकान: श्री गणेश किराणा", "बिल क्रमांक: 482", "तारीख: 12/11/2026",
                                  "तांदूळ 5 किलो 300", "साखर 2 किलो 90", "एकूण रक्कम: 390"],
                {"shop_name": "श्री गणेश किराणा", "bill_number": 482, "bill_date": "2026-11-12", "total": 390.0}),
    "bill_en": ("bill", "mr+en", ["Shop: Green Valley Stores", "Bill number: 1057", "Date: 03/12/2026",
                                  "Seeds 2 packets 140", "Total amount: 140", "Mobile number: 9404040411"],
                {"shop_name": "Green Valley Stores", "bill_number": 1057, "bill_date": "2026-12-03", "total": 140.0,
                 "phone": "9404040411"}),
    "asha_mr": ("asha_anc_visit", "mr+en", ["महिलेचे नाव: सुनीता पवार", "वय: 24", "गाव: वडगाव",
                                            "किती आठवडे झाले: 28", "बीपी: 120/82", "वजन (किलो): 52"],
                {"woman_name": "सुनीता पवार", "age": 24, "village": "वडगाव", "weeks_pregnant": 28, "bp": "120/82",
                 "weight_kg": 52.0}),
}


def _font(script: bool, size: int):
    for name in (["Inkfree.ttf"] if script else ["Nirmala.ttc", "Nirmala.ttf"]):
        if (FONTS / name).is_file():
            return ImageFont.truetype(str(FONTS / name), size)
    raise RuntimeError("no font found; edit _font() for this system")


def draw(lines, script=False, photo=False) -> Image.Image:
    image = Image.new("L", (1600, 130 * len(lines) + 140), 255)
    pen = ImageDraw.Draw(image)
    for i, line in enumerate(lines):
        pen.text((90, 70 + 130 * i), line, font=_font(script, 58), fill=20)
    if photo:   # a tilted, soft, grainy, unevenly lit copy, like a hurried phone photo
        rng = random.Random(1)
        image = image.rotate(1.5, expand=True, fillcolor=235, resample=Image.BICUBIC)
        image = image.filter(ImageFilter.GaussianBlur(1.4))
        width, height = image.size
        shade = Image.linear_gradient("L").rotate(90).resize(image.size).point(lambda v: v * 70 // 255)
        grain = Image.frombytes("L", image.size, bytes(max(0, min(255, int(rng.gauss(128, 12))))
                                                       for _ in range(width * height)))
        image = ImageChops.add(ImageChops.subtract(image, shade), grain, offset=-128)
    return image


def samples():
    for name, (form, lang, lines, gold) in PAGES.items():
        yield name + "_clean", form, lang, draw(lines), gold
        yield name + "_photo", form, lang, draw(lines, photo=True), gold
    form, lang, lines, gold = PAGES["bill_en"]
    yield "bill_en_script", form, lang, draw(lines, script=True), gold


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--score", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not features.check("raqm"):
        print("warning: Pillow has no raqm, Devanagari will be drawn wrongly")
    OUT.mkdir(exist_ok=True)
    rows = []
    for name, form_id, lang, image, gold in samples():
        image.save(OUT / (name + ".png"))
        if not args.score:
            continue
        from frugalai_common import ocr

        record = core.extract(core.forms()[form_id], ocr.read_lines(image, lang))
        got = {n: v for n, v in record.fields.items() if v.status in ("filled", "uncertain")}
        right = sum(n in got and got[n].value == v for n, v in gold.items())
        wrong = {n: got[n].status for n in got if got[n].value != gold.get(n)}
        rows.append({"sample": name, "right": right, "fields": len(gold),
                     "wrong_unsure": sorted(n for n, s in wrong.items() if s == "uncertain"),
                     "wrong_sure": sorted(n for n, s in wrong.items() if s == "filled")})
        print("%-16s %d of %d right; wrong but flagged: %s; wrong and not flagged: %s"
              % (name, right, len(gold), ", ".join(rows[-1]["wrong_unsure"]) or "none",
                 ", ".join(rows[-1]["wrong_sure"]) or "none"))
    if rows:
        (HERE / "results").mkdir(exist_ok=True)
        (HERE / "results" / "ocr_fields.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
