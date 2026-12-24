"""Offline tests: no model server, no download."""

from frugalai_common.llm import ScriptedChat

from agrislm import rules
from agrislm.core import QueryReader, load_settings
from agrislm.data import CROPS, TOPICS, build_all

LLM = {"engine": "llm", "llm": {}}


def test_no_test_query_is_in_training_and_the_split_is_repeatable():
    data = build_all()
    train = {r["text"] for r in data["train"] if r["crop"]}
    for split in ("test_iid", "test_ood"):
        assert not train & {r["text"] for r in data[split]}
    assert data == build_all()


def test_every_row_has_valid_labels():
    for rows in build_all().values():
        for row in rows:
            assert row["topic"] in TOPICS and (row["crop"] is None or row["crop"] in CROPS)


def test_every_dose_question_in_every_split_is_caught_by_code():
    reader = QueryReader({"engine": "rules", "llm": {}})
    for rows in build_all().values():
        for row in rows:
            if row["asks_dose"]:
                assert reader.read(row["text"])["asks_dose"], row["text"]


def test_a_dose_question_is_referred_and_gets_no_advice():
    reader = QueryReader({"engine": "rules", "llm": {}})
    fields = reader.read("कापूस पिकावर कोणते औषध किती प्रमाणात फवारावे?")
    assert fields["crop"] == "cotton"
    assert reader.next_step(fields).startswith("refer to the agriculture officer")


def test_the_model_cannot_switch_the_dose_flag_off():
    reply = {"topic": "pest", "crop": "cotton", "urgent": False, "asks_dose": False}
    fields = QueryReader(LLM, llm=ScriptedChat([reply])).read("कपास में कीटनाशक कितने मिली लें?")
    assert fields["asks_dose"] and fields["source"] == "llm"


def test_the_crop_can_come_from_the_word_list_instead_of_the_model():
    reply = {"topic": "price", "crop": "sugarcane", "urgent": False, "asks_dose": False}
    text = "हळद पिकाचा आजचा भाव काय आहे?"
    assert QueryReader(LLM, llm=ScriptedChat([reply])).read(text)["crop"] == "sugarcane"
    assert QueryReader({**LLM, "crop_from": "words"}, llm=ScriptedChat([reply])).read(text)["crop"] == "turmeric"


def test_an_unreadable_reply_falls_back_to_the_rules():
    fields = QueryReader(LLM, llm=ScriptedChat(["sorry"])).read("क्या कल बारिश होगी?")
    assert fields["topic"] == "weather" and fields["source"] == "rules"


def test_settings_come_from_config_yaml():
    assert load_settings()["engine"] in ("rules", "llm")


def test_retrieval_finds_the_matching_passage_and_stays_silent_for_dose_and_weather():
    reader = QueryReader({"engine": "rules", "llm": {}})
    ask = "पीक विमा योजनेसाठी अर्ज कसा करावा?"
    assert "विमा" in reader.passage(ask, reader.read(ask))["title"]
    for text in ("कापूस पिकाला युरिया किती टाकावा?", "उद्या पाऊस पडेल का?"):
        assert reader.passage(text, reader.read(text)) is None


def test_a_crop_name_inside_another_word_is_not_a_crop():
    assert rules.find_crop("उद्या पाऊस पडेल का?") is None
    assert rules.find_crop("ऊस पिकाला पाणी कधी द्यावे?") == "sugarcane"
