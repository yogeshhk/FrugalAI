"""Text lines read off a photographed form or bill, to a record that the ask-back dialogue can finish.

Plain code first: a printed "label: value" line fills the field whose label it names. The value is checked by the same
code as a spoken answer (voiceform.dialogue.parse_answer), so nothing that is not on the page gets in. A value from a
badly read line is marked unsure, and the dialogue asks about it. A model is optional and its values are unsure too.
"""

import re
import sys
from pathlib import Path
from typing import List

ROOT = Path(__file__).resolve().parents[1]
for _folder in (ROOT.parent / "voice-form", ROOT.parent / "common"):     # reuse, not copies
    if str(_folder) not in sys.path:
        sys.path.append(str(_folder))

from frugalai_common.ocr import Line  # noqa: E402
from voiceform import normalize as nz  # noqa: E402
from voiceform.dialogue import parse_answer  # noqa: E402
from voiceform.record import FILLED, INVALID, UNCERTAIN, FieldValue, Record  # noqa: E402
from voiceform.schema import FormSpec, load_forms  # noqa: E402

SURE = 60.0   # below this OCR confidence (0 to 100) a line's value is asked about
_SEP = re.compile(r"\s*(?::|=|：|;| - )\s*")     # ";" because a colon is often read as one
_SKIP = {nz.fold(w) for w in ("of", "the", "no", "क्र")}


def forms() -> dict:
    """voice-form's forms, plus this project's own (the bill)."""
    return {**load_forms(ROOT.parent / "voice-form" / "forms"), **load_forms(ROOT / "forms")}


def _tokens(text: str) -> set:
    return {nz.fold(t).strip(".") for t in re.split(r"[\s(),/.]+", text or "")} - _SKIP - {""}


def field_for(form: FormSpec, key: str):
    """The one field whose label (any language) matches the words before the colon; None if none or two."""
    said = _tokens(key)
    if not said:
        return None
    scores = {}
    for f in form.fields:
        best = (0.0, 0.0)
        for label in [f.label, *f.labels.values()]:
            words = _tokens(label)
            both = said & words
            if words and both:
                best = max(best, (len(both) / len(said), len(both) / len(words)))
        if best[0] >= 0.6:
            scores[f.name] = best
    top = [n for n, s in scores.items() if s == max(scores.values())]
    return top[0] if len(top) == 1 else None


def extract(form: FormSpec, lines: List[Line], today=None) -> Record:
    record = Record(form.id, "mr", transcript="\n".join(line.text for line in lines))
    for line in lines:
        parts = _SEP.split(line.text, maxsplit=1)
        if len(parts) != 2 or not parts[1].strip():
            continue
        name = field_for(form, parts[0])
        if name is None:
            continue
        fv = parse_answer(form.get(name), parts[1].strip(" |_"), today)
        if fv.status == FILLED:
            fv.source = "ocr"
            if line.confidence < SURE:
                fv.status = UNCERTAIN
        old = record.fields.get(name)
        if old and old.status != INVALID and fv.status != INVALID and old.value != fv.value:
            fv = FieldValue(name, status=INVALID, note="पानावर दोन वेगवेगळी उत्तरे आहेत")
        elif old and old.status != INVALID and fv.status == INVALID:
            continue
        record.fields[name] = fv
    return record


def fill_gaps(form: FormSpec, record: Record, llm, today=None) -> Record:
    """Ask a small model for the required fields that code did not find. Whatever it finds is unsure."""
    from voiceform.extract import fill

    gaps = [f.name for f in form.fields if f.required and record.fields.get(f.name, FieldValue(f.name)).status
            not in (FILLED, UNCERTAIN)]
    if gaps:
        found, _ = fill(form, record.transcript, "mr", route="direct", llm=llm, today=today)
        for name in gaps:
            fv = found.fields.get(name)
            if fv and fv.status == FILLED:
                fv.status = UNCERTAIN
                record.fields[name] = fv
    return record
