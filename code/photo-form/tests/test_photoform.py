"""Lines of text (as if read by OCR) to fields and questions. No picture, model or OCR program needed."""

import datetime as dt

from photoform import core
from voiceform.dialogue import CHECKING, CONFIRMING, DONE, Dialogue

from frugalai_common.ocr import Line, group

TODAY = dt.date(2026, 12, 25)
FORMS = core.forms()
BILL = FORMS["bill"]


def _lines(*texts, confidence=90.0):
    return [Line(t, confidence) for t in texts]


def test_marathi_and_english_labels_fill_the_same_fields():
    mr = core.extract(BILL, _lines("दुकान: श्री गणेश किराणा", "बिल क्रमांक: ४८२", "तारीख: 12/11/2026",
                                   "एकूण रक्कम: 390"), TODAY)
    en = core.extract(BILL, _lines("Shop: Green Valley", "Bill number: 482", "Date: 12/11/2026",
                                   "Total amount: 390"), TODAY)
    assert mr.values()["bill_number"] == en.values()["bill_number"] == 482
    assert mr.values()["total"] == en.values()["total"] == 390.0
    assert mr.values()["shop_name"] == "श्री गणेश किराणा"


def test_missing_and_unreadable_fields_are_asked_not_guessed():
    record = core.extract(BILL, _lines("दुकान: गणेश", "बिल क्रमांक: ??", "तांदूळ 5 किलो 300"), TODAY)
    assert record.values() == {"shop_name": "गणेश"}
    talk = Dialogue(BILL, record, today=TODAY)
    talk.start()
    assert talk.field == "bill_number"
    for answer in ("482", "12 नोव्हेंबर", "390"):
        talk.answer(answer)
    assert talk.state == CONFIRMING
    talk.answer("हो")
    assert talk.state == DONE


def test_a_badly_read_line_is_checked_with_the_person():
    lines = _lines("दुकान: गणेश", "बिल क्रमांक: 482", "तारीख: 12/11/2026") + _lines("एकूण रक्कम: 890", confidence=30)
    talk = Dialogue(BILL, core.extract(BILL, lines, TODAY), today=TODAY)
    talk.start()
    assert talk.state == CHECKING and talk.field == "total"


def test_two_different_values_for_one_field_are_asked():
    record = core.extract(BILL, _lines("Total amount: 390", "Total amount: 410"), TODAY)
    assert "total" not in record.values()


def test_a_label_must_match_one_field():
    assert core.field_for(BILL, "तांदूळ") is None
    asha = FORMS["asha_anc_visit"]
    assert core.field_for(asha, "Name") == "woman_name"
    assert core.field_for(asha, "वय") == "age"


def test_pieces_are_put_back_into_lines():
    def box(x, y):
        return [(x, y), (x + 50, y), (x + 50, y + 20), (x, y + 20)]

    lines = group([(box(100, 2), "482", 0.9), (box(0, 0), "Bill:", 0.5), (box(0, 60), "Date", 0.8)])
    assert [line.text for line in lines] == ["Bill: 482", "Date"]
    assert lines[0].confidence == 50
