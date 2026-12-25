"""Ask back, one field at a time, in Marathi, until a form's required fields are filled and confirmed.

Plain code only: no model, no microphone, no UI. A Dialogue takes text (typed, or what a speech model heard) and returns
the next thing to say. The first long utterance may be read by the model as before (VoiceForm.read); every follow-up
answer belongs to the one field that was asked, so code alone parses it and nothing can be invented.

    talk = Dialogue(form, record)      # record: from VoiceForm, or None for an empty form
    say = talk.start()
    say = talk.answer("चोवीस")          # until talk.state is DONE, MANUAL or CANCELLED

The person can say रद्द करा (cancel) or बदला with a field's name (correct). After MAX_TRIES unusable answers a field is
left empty for filling by hand, and an incomplete record is never marked confirmed.

Command line, from code/voice-form:  python -m voiceform.dialogue --form asha_anc_visit
"""

import argparse
import re
import sys
from pathlib import Path
from typing import List, Optional

from . import normalize as nz
from .record import (FILLED, INVALID, MISSING, UNCERTAIN, FieldValue, Record, coerce, grounded, label_words,
                     strip_label_words)
from .schema import FieldSpec, FormSpec, load_forms

ASKING, CHECKING, CONFIRMING, CHOOSING = "asking", "checking", "confirming", "choosing"
DONE, MANUAL, CANCELLED = "done", "manual", "cancelled"
MAX_TRIES = 3

LANG = "mr"


def _words(*phrases: str) -> set:
    return {nz.fold(p) for p in phrases}


_CANCEL = _words("रद्द", "रद्द करा", "रद्द कर", "बंद करा", "थांबा", "cancel", "stop")
_CHANGE = _words("बदला", "बदल", "बदलायचे", "बदलायचं", "दुरुस्त", "दुरुस्ती", "सुधारा", "change")
_YES = _words("हो", "होय", "हां", "बरोबर", "हो बरोबर", "बरोबर आहे", "हो बरोबर आहे", "yes")
_NO = _words("नाही", "चूक", "चूक आहे", "चुकीचे", "बरोबर नाही", "no")
_DONT_KNOW = _words("माहित नाही", "माहीत नाही", "ठाऊक नाही", "आठवत नाही", "पता नहीं", "don't know", "skip")
_FILLER = _words("माझं", "माझे", "माझा", "माझी", "आमचे", "आमचं", "तिचे", "तिचं", "त्यांचे", "त्यांचं")
_TAIL = _words("आहे", "आहेत")

# Why an answer was not accepted, by field type.
_WHY = {"int": "एकच पूर्ण आकडा सांगा", "float": "एकच आकडा सांगा", "phone": "दहा अंकी मोबाईल नंबर सांगा",
        "date": "तारीख सांगा, जसे १२ नोव्हेंबर", "bp": "बीपी असा सांगा: १२० बाय ८०", "bool": "हो किंवा नाही सांगा",
        "enum": "दिलेल्या पर्यायांपैकी एक सांगा", "text": "उत्तर स्पष्ट नाही, पुन्हा सांगा",
        "pattern": "अक्षरे आणि आकडे पुन्हा सांगा"}


def _plain(text: str) -> str:
    """The whole utterance as one folded string without punctuation, for command words."""
    return nz.fold(" ".join(nz.tokens(text or "")))


def parse_answer(spec: FieldSpec, text: str, today=None) -> FieldValue:
    """One answer to one question. FILLED only when the value is in the words said; otherwise INVALID with a reason."""
    text = (text or "").strip()
    bad = FieldValue(spec.name, status=INVALID, note=_WHY[spec.type], evidence=text)
    plain = _plain(text)
    if not plain or plain in _DONT_KNOW:
        return bad
    norm = nz.normalize_text(text)
    raw = text
    if spec.type == "text":
        words = norm.split() if not spec.free_text else text.split()
        while words and nz.fold(words[0]) in _FILLER:
            words = words[1:]
        words = strip_label_words(" ".join(words), spec).split()
        while words and not spec.free_text and nz.fold(words[-1].strip(".।")) in _TAIL:
            words = words[:-1]
        raw = " ".join(words)
        too_long = not spec.free_text and len(words) > 6
        if plain in _YES | _NO or too_long or not any(c.isalpha() for c in raw):
            return bad
    elif spec.type in ("int", "float"):
        if len(set(re.findall(r"\d+(?:\.\d+)?", norm))) != 1:   # none, or two numbers: which one?
            return bad
        raw = norm
    elif spec.type == "enum":
        said = [(key, s) for key, synonyms in spec.options.items() for s in synonyms
                if grounded(FieldSpec(spec.name, "enum", options={key: [s]}), key, text)]
        # A synonym inside a longer one that was also said does not count ('पंप' inside 'फवारणी पंप').
        keys = {k for k, s in said if not any(s != other and s in other for _, other in said)}
        if len(keys) != 1 or set(plain.split()) & _words("नाही", "नहीं"):
            return bad
        raw = keys.pop()
    fv = coerce(spec, raw, today)
    if fv.status != FILLED:
        if spec.type in ("int", "float") and fv.value is not None:
            fv.note = "%s ते %s या मर्यादेत आकडा सांगा" % (nz._fmt(spec.min), nz._fmt(spec.max))
        else:
            fv.note = _WHY[spec.type]
        fv.status = INVALID
        return fv
    if spec.type not in ("text", "enum") and not grounded(spec, fv.value, text, today):
        return bad
    fv.evidence, fv.source = text, "user"
    return fv


class Dialogue:
    def __init__(self, form: FormSpec, record: Optional[Record] = None, today=None, max_tries: int = MAX_TRIES):
        self.form, self.today, self.max_tries = form, today, max_tries
        self.record = record or Record(form.id, LANG)
        self.record.confirmed = False
        self.state = ASKING
        self.field: Optional[str] = None
        self.tries = {}
        self.by_hand: List[str] = []   # fields given up on: left empty for a person to type

    # ------------------------------------------------------------------ what to say
    def _label(self, name: str) -> str:
        return self.form.get(name).label_in(LANG)

    def _value(self, name: str) -> FieldValue:
        return self.record.fields.get(name) or FieldValue(name)

    def _question(self) -> str:
        spec = self.form.get(self.field)
        q = "कृपया %s सांगा." % self._label(self.field)
        if spec.type == "enum":
            q += " पर्याय: " + ", ".join(next((s for s in syn if re.search(r"[ऀ-ॿ]", s)), key)
                                        for key, syn in spec.options.items()) + "."
        return q

    def summary(self) -> str:
        """Every value that would be saved, optional unsure ones included, so nothing is confirmed unheard."""
        return "; ".join("%s: %s" % (self._label(f.name), self._value(f.name).value) for f in self.form.fields
                         if self._value(f.name).status in (FILLED, UNCERTAIN))

    def start(self) -> str:
        needed = [f.name for f in self.form.fields if f.required and self._value(f.name).status != FILLED]
        intro = ""
        if needed:
            intro = "आवश्यक माहिती बाकी आहे: %s. (थांबण्यासाठी 'रद्द करा' म्हणा.) " % ", ".join(map(self._label, needed))
        return intro + self._next()

    def _next(self) -> str:
        """The next required field that is unfilled or unsure; else read back; else hand over to the person."""
        for f in self.form.fields:
            status = self._value(f.name).status
            if not f.required or status == FILLED or f.name in self.by_hand:
                continue
            self.field = f.name
            if status == UNCERTAIN:
                self.state = CHECKING
                return "%s: %s. हे बरोबर आहे का? हो किंवा नाही." % (self._label(f.name), self._value(f.name).value)
            self.state = ASKING
            why = self._value(f.name).note if status == INVALID else ""
            return self._question() + (" (%s)" % why if why else "")
        self.field = None
        if self.by_hand:
            self.state = MANUAL
            return ("ही माहिती मला समजली नाही, ती हाताने भरा: %s. काहीही जतन केलेले नाही."
                    % ", ".join(map(self._label, self.by_hand)))
        self.state = CONFIRMING
        return "%s. हे बरोबर आहे का? हो, नाही, किंवा 'रद्द करा'." % self.summary()

    # ------------------------------------------------------------------ what was said
    def answer(self, text: str) -> str:
        if self.state in (DONE, CANCELLED):
            return "संवाद संपला आहे."
        plain = _plain(text)
        if plain in _CANCEL:
            self.state, self.field = CANCELLED, None
            self.record.fields.clear()
            return "रद्द केले. काहीही जतन केलेले नाही."
        words = plain.split()
        # Short utterances only: 'पार्ट बदला' inside a long problem description is not a command.
        if len(words) <= 4 and set(words) & _CHANGE:
            return self._change(words)
        if self.state == CHOOSING:
            return self._change(words)
        if self.state == CONFIRMING:
            return self._confirm(plain)
        if self.state == CHECKING:
            return self._check(plain)
        if self.state == MANUAL:
            return "बदलण्यासाठी क्षेत्राचे नाव आणि 'बदला' म्हणा, किंवा 'रद्द करा'."
        fv = parse_answer(self.form.get(self.field), text, self.today)
        if fv.status != FILLED:
            return self._failed(fv.note)
        self.record.fields[self.field] = fv
        return self._next()

    def _failed(self, why: str) -> str:
        """Count an unusable reply. After max_tries the field (or the confirmation) is given up, never guessed."""
        key = self.field or self.state
        self.tries[key] = self.tries.get(key, 0) + 1
        if self.tries[key] < self.max_tries:
            return "%s. %s" % (why, self._question() if self.field else "पुन्हा सांगा.")
        if self.field is None:
            self.state = MANUAL
            return "उत्तर समजले नाही. काहीही जतन केलेले नाही; फॉर्म हाताने तपासा."
        self.record.fields.pop(self.field, None)
        self.by_hand.append(self.field)
        return "%s हाताने भरावे लागेल. %s" % (self._label(self.field), self._next())

    def _check(self, plain: str) -> str:
        if plain in _YES:
            self.record.fields[self.field].status = FILLED
        elif plain in _NO:
            self.record.fields.pop(self.field, None)
        else:
            return self._failed("हो किंवा नाही सांगा")
        return self._next()

    def _confirm(self, plain: str) -> str:
        if plain in _YES:
            self.record.confirmed, self.state = True, DONE
            return "धन्यवाद. माहिती निश्चित झाली."
        if plain in _NO:
            self.state = CHOOSING
            return "कोणती माहिती बदलायची? क्षेत्राचे नाव सांगा."
        return self._failed("हो किंवा नाही सांगा")

    def _find(self, words: List[str]) -> Optional[str]:
        """The one field whose label words were said (a case ending may follow); None if none or a tie."""
        scores = {}
        for f in self.form.fields:
            hits = [lw for lw in label_words(f)
                    if any(w == lw or (len(lw) >= 3 and w.startswith(lw)) for w in words)]
            if hits:
                scores[f.name] = len(hits)
        best = [n for n, s in scores.items() if s == max(scores.values())]
        return best[0] if len(best) == 1 else None

    def _change(self, words: List[str]) -> str:
        name = self._find([w for w in words if w not in _CHANGE])
        if name is None:
            if self.state == CHOOSING:
                self.field = None
                again = self._failed("क्षेत्र ओळखले नाही")
                return again
            self.state, self.field = CHOOSING, None
            return "कोणती माहिती बदलायची? क्षेत्राचे नाव सांगा."
        self.record.fields.pop(name, None)
        self.record.confirmed = False
        self.tries.pop(name, None)
        if name in self.by_hand:
            self.by_hand.remove(name)
        self.field, self.state = name, ASKING
        return self._question()


def main(argv=None) -> None:
    """Typed dialogue. An answer that is the path of an audio file is transcribed by the speech model first."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="voiceform.dialogue", description=__doc__.splitlines()[0])
    ap.add_argument("--form", default="asha_anc_visit")
    ap.add_argument("--first", help="first utterance, text or audio file, read by the normal pipeline")
    ap.add_argument("--route", default="rules", choices=["rules", "direct", "translate"],
                    help="how --first is read; rules needs no model server")
    ap.add_argument("--save", action="store_true", help="after confirmation, save to the sinks in config.yaml")
    args = ap.parse_args(argv)

    from . import config
    from .core import VoiceForm

    form = load_forms()[args.form]
    vf = VoiceForm(route=args.route)

    def heard(said: str) -> str:
        """Typed text as it is; an audio path becomes what the speech model heard."""
        if said.lower().endswith((".wav", ".m4a", ".mp3")) and Path(said).is_file():
            from . import audio

            said = vf.load_speech().transcribe(audio.load(said), LANG).text
            print("ऐकले:", said)
        return said

    record = None
    if args.first:
        vf.start(args.form, LANG)
        record = vf.read(heard(args.first)).record
    talk = Dialogue(form, record)
    print(talk.start())
    while talk.state not in (DONE, CANCELLED, MANUAL):
        try:
            said = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nथांबले. काहीही जतन केलेले नाही.")
            return
        print(talk.answer(heard(said)))
    if talk.state == DONE and args.save:
        from .sinks import send

        for name, path in send(talk.record, form, sinks=config.SINKS, outbox=config.OUTBOX_DIR).items():
            print("saved", name, Path(path).name)


if __name__ == "__main__":
    main()
