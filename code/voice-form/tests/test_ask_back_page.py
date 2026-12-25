"""The ask-back conversation in the core and on the demo page. Offline: fake model, fake speech, no browser."""

import datetime as dt
from pathlib import Path

import numpy as np
import pytest

from voiceform import audio
from voiceform.asr import FakeASR
from voiceform.core import VoiceForm
from voiceform.dialogue import CANCELLED, DONE, MANUAL
from voiceform.llm import FakeLLM
from voiceform.record import UNCERTAIN, FieldValue

APP = Path(__file__).resolve().parents[1] / "app.py"
TODAY = dt.date(2026, 10, 31)
SAID = "नाव सुनीता पवार. गाव मोरगाव."
ASK = "Ask me, one question at a time (Marathi)"


def _vf(tmp_path, lang="mr", asr=None):
    """The fake model reads the name and the village; age and weeks are left to ask."""
    llm = FakeLLM([{"woman_name": {"value": "सुनीता पवार", "evidence": "नाव सुनीता पवार"},
                    "village": {"value": "मोरगाव", "evidence": "गाव मोरगाव"}}])
    vf = VoiceForm(llm=llm, asr=asr, outbox=tmp_path, today=TODAY)
    vf.start("asha_anc_visit", lang)
    return vf


# ---------------------------------------------------------------------- core
def test_core_asks_updates_the_turn_and_never_saves_by_itself(tmp_path):
    vf = _vf(tmp_path)
    vf.read(SAID)
    assert "वय" in vf.ask_back() and vf.asking() and len(vf.turn.questions) == 2
    vf.reply("चोवीस")
    assert len(vf.turn.questions) == 1 and "24" in vf.turn.english
    vf.reply("वीस आठवडे")
    vf.reply("हो")
    assert vf.talk.state == DONE and not vf.asking() and vf.can_save()
    assert [who for who, _ in vf.exchange] == ["asked"] + ["heard", "asked"] * 3
    assert not any(tmp_path.iterdir())
    vf.confirm_and_save()
    assert any(tmp_path.iterdir()) and not vf.can_ask_back()


def test_core_takes_a_spoken_answer(tmp_path):
    vf = _vf(tmp_path, asr=FakeASR(["चोवीस"]))
    vf.read(SAID)
    vf.ask_back()
    wav = audio.save_wav(tmp_path / "a.wav", np.zeros(16000, dtype=np.float32))
    vf.reply_bytes(wav.read_bytes())
    assert vf.turn.record.values()["age"] == 24 and ("heard", "चोवीस") in vf.exchange


def test_core_cancel_and_give_up(tmp_path):
    vf = _vf(tmp_path)
    vf.read(SAID)
    vf.ask_back()
    assert "रद्द" in vf.reply("रद्द करा")
    assert vf.turn is None and vf.talk is None and not vf.can_save()
    vf.read(SAID)
    vf.ask_back()
    for _ in range(6):
        vf.reply("माहित नाही")
    assert vf.talk.state == MANUAL and not vf.can_save()
    with pytest.raises(RuntimeError):
        vf.reply("चोवीस")


def test_core_asks_back_in_marathi_only_and_after_a_first_utterance(tmp_path):
    vf = _vf(tmp_path)
    with pytest.raises(RuntimeError):
        vf.ask_back()
    vf = _vf(tmp_path, lang="hi")
    vf.read(SAID)
    assert not vf.can_ask_back()


def test_a_new_utterance_ends_the_conversation(tmp_path):
    vf = _vf(tmp_path)
    vf.read(SAID)
    vf.ask_back()
    vf.read(SAID)
    assert vf.talk is None and vf.exchange == [] and not vf.turn.record.confirmed


def test_the_read_back_names_an_unsure_optional_value(tmp_path):
    vf = _vf(tmp_path)
    vf.read(SAID)
    vf.turn.record.fields["weight_kg"] = FieldValue("weight_kg", 52.5, UNCERTAIN)
    vf.ask_back()
    vf.reply("चोवीस")
    assert "52.5" in vf.reply("वीस")          # it would be saved, so it is read back


# ---------------------------------------------------------------------- page
@pytest.fixture
def page(tmp_path, monkeypatch):
    testing = pytest.importorskip("streamlit.testing.v1")
    from frugalai_common import demo

    monkeypatch.setattr(demo, "bind_problem", lambda address: "")
    monkeypatch.setattr(demo, "lm_models", lambda *a, **k: None)     # no look at a real server
    monkeypatch.setattr(demo, "wifi_state", lambda: "not checked")
    monkeypatch.setattr(demo, "install_guard", lambda *a, **k: None)  # process-wide: keep it out of other tests
    at = testing.AppTest.from_file(str(APP), default_timeout=60)
    at.session_state["vf"] = _vf(tmp_path)
    return at.run()


def _click(at, label):
    next(b for b in at.button if b.label == label).click()
    at.run()
    assert not at.exception
    return at


def _answer(at, text):
    at.text_input[0].input(text)
    return _click(at, "Answer")


def _labels(at):
    return [b.label for b in at.button]


def test_page_asks_reads_back_and_saves_only_on_the_button(page, tmp_path):
    assert not page.exception and ASK not in _labels(page)
    page.text_area[0].input(SAID)
    _click(page, "Fill from text")
    _click(page, ASK)
    assert "Fill from text" not in _labels(page)          # one input at a time
    for said in ("चोवीस", "वीस", "हो"):
        _answer(page, said)
    vf = page.session_state["vf"]
    assert vf.talk.state == DONE and not any(tmp_path.iterdir())
    _click(page, "Confirm and save")
    assert vf.saved and any(tmp_path.iterdir())


def test_page_cancel_says_so_and_starts_again(page):
    page.text_area[0].input(SAID)
    _click(page, "Fill from text")
    _click(page, ASK)
    _answer(page, "रद्द करा")
    assert page.session_state["vf"].turn is None
    assert any("रद्द" in i.value for i in page.info) and "Fill from text" in _labels(page)


def test_page_stop_keeps_the_form(page):
    page.text_area[0].input(SAID)
    _click(page, "Fill from text")
    _click(page, ASK)
    _answer(page, "चोवीस")
    _click(page, "Stop asking, keep the form")
    assert page.session_state["vf"].turn.record.values()["age"] == 24 and ASK in _labels(page)
