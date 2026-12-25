"""The ask-back dialogue: incomplete, wrong, corrected and cancelled input. Text only: no model, no microphone."""

import datetime as dt

from voiceform.dialogue import (ASKING, CANCELLED, CHECKING, CHOOSING, CONFIRMING, DONE, MANUAL, Dialogue,
                                parse_answer)
from voiceform.record import FILLED, INVALID, UNCERTAIN, FieldValue, Record
from voiceform.schema import load_forms

FORMS = load_forms()
ASHA = FORMS["asha_anc_visit"]      # required: woman_name, age, village, weeks_pregnant
TICKET = FORMS["service_ticket"]
SIR = FORMS["sir_enumeration"]
TODAY = dt.date(2026, 10, 31)


def _record(form, **values):
    return Record(form.id, "mr", fields={k: FieldValue(k, v, FILLED) for k, v in values.items()})


def _talk(record=None):
    talk = Dialogue(ASHA, record, today=TODAY)
    talk.start()
    return talk


def test_incomplete_input_is_asked_one_field_at_a_time():
    talk = Dialogue(ASHA, _record(ASHA, woman_name="सुनीता पवार", village="मोरगाव"))
    first = talk.start()
    assert talk.field == "age" and "वय" in first and "किती आठवडे झाले" in first   # the list, then one question
    second = talk.answer("चोवीस")
    assert talk.field == "weeks_pregnant" and "वय सांगा" not in second
    talk.answer("वीस आठवडे")
    assert talk.state == CONFIRMING
    talk.answer("हो")
    assert talk.state == DONE and talk.record.confirmed
    assert talk.record.values()["age"] == 24 and talk.record.values()["weeks_pregnant"] == 20


def test_wrong_answers_are_refused_with_a_reason():
    talk = _talk(_record(ASHA, woman_name="सुनीता", village="मोरगाव"))
    for said in ("पाच", "चोवीस की पंचवीस"):       # out of range, two numbers
        talk.answer(said)
        assert talk.field == "age" and "age" not in talk.record.values()


def test_retry_limit_leaves_the_field_for_a_person_and_never_confirms():
    talk = _talk(_record(ASHA, woman_name="सुनीता", village="मोरगाव"))
    for said in ("माहित नाही", "", "अं"):
        reply = talk.answer(said)
    assert talk.by_hand == ["age"] and "हाताने" in reply and talk.field == "weeks_pregnant"
    talk.answer("वीस")
    assert talk.state == MANUAL and not talk.record.confirmed and "age" not in talk.record.values()
    talk.answer("हो")
    assert not talk.record.confirmed
    talk.answer("वय बदला")                          # a person may still try that field again
    talk.answer("चोवीस")
    assert talk.state == CONFIRMING


def test_correction_at_read_back_and_in_the_middle():
    talk = _talk(_record(ASHA, woman_name="सुनीता", village="मोरगाव", age=24))
    talk.answer("वय बदला")
    assert talk.state == ASKING and talk.field == "age"
    talk.answer("पंचवीस")
    talk.answer("वीस")
    talk.answer("नाही")
    assert talk.state == CHOOSING
    talk.answer("गाव")
    talk.answer("केडगाव")
    talk.answer("हो")
    assert talk.state == DONE
    assert talk.record.values() == {"woman_name": "सुनीता", "village": "केडगाव", "age": 25, "weeks_pregnant": 20}


def test_cancel_discards_everything():
    talk = _talk()
    talk.answer("सुनीता पवार")
    talk.answer("रद्द करा")
    assert talk.state == CANCELLED and talk.record.values() == {} and not talk.record.confirmed
    talk.answer("हो")
    assert talk.state == CANCELLED


def test_unsure_value_is_checked_not_trusted():
    record = _record(ASHA, woman_name="सुनीता", village="मोरगाव", weeks_pregnant=20)
    record.fields["age"] = FieldValue("age", 42, UNCERTAIN)
    talk = _talk(record)
    assert talk.state == CHECKING and talk.field == "age"
    talk.answer("नाही")
    assert talk.state == ASKING and "age" not in talk.record.values()


def test_answers_keep_only_what_was_said():
    def get(form, name, said):
        fv = parse_answer(form.get(name), said, TODAY)
        return fv.value if fv.status == FILLED else INVALID

    assert get(ASHA, "woman_name", "माझं नाव सुनीता पवार आहे") == "सुनीता पवार"
    assert get(ASHA, "woman_name", "हो") == INVALID
    assert get(TICKET, "phone", "नऊ चार शून्य चार शून्य चार शून्य चार एक एक") == "9404040411"
    assert get(TICKET, "phone", "नऊ चार शून्य") == INVALID
    assert get(TICKET, "product", "फवारणी पंप") == "sprayer"
    assert get(TICKET, "product", "पंप आणि ट्रॅक्टर") == INVALID
    assert get(SIR, "gender", "मोबाईल") == INVALID          # 'बाई' inside a longer word is not a gender
    assert get(SIR, "relation", "वडील") == "father"


def test_change_word_inside_a_problem_description_is_not_a_command():
    talk = Dialogue(TICKET, _record(TICKET, customer_name="हरी", phone="9404040411", village="मोरगाव",
                                    product="water_pump"))
    talk.start()
    assert talk.field == "problem"
    talk.answer("मोटर आवाज करते आणि तिचा पार्ट लगेच बदला")
    assert talk.state == CONFIRMING and "पार्ट" in talk.record.values()["problem"]
