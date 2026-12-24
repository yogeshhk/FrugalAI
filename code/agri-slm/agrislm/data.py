"""Synthetic farmer queries in Marathi and Hindi, generated from templates with a fixed seed.

Nothing is downloaded, so there is no licence question. The split tests generalisation, as in finetune-slm:

  train     templates TRAIN_T and extra_templates.json, crops CROPS_TRAIN
  test_iid  templates TRAIN_T, crops CROPS_TEST  (same phrasings, new crops)
  test_ood  templates TEST_T,  crops CROPS_TEST  (phrasings never seen in training; the rules are not tuned on them)

Every row is {"text", "lang", "topic", "crop", "urgent", "asks_dose"}. The templates were drafted by Claude and
are not reviewed by a native reader or a farmer: they show the method, not what farmers really say.
"""

import json
import random
from pathlib import Path

TOPICS = ["pest", "fertiliser", "irrigation", "weather", "price", "scheme", "other"]

# crop id -> (Marathi, Hindi)
CROPS = {
    "cotton": ("कापूस", "कपास"),
    "soybean": ("सोयाबीन", "सोयाबीन"),
    "onion": ("कांदा", "प्याज"),
    "tomato": ("टोमॅटो", "टमाटर"),
    "wheat": ("गहू", "गेहूं"),
    "sugarcane": ("ऊस", "गन्ना"),
    "chilli": ("मिरची", "मिर्च"),
    "gram": ("हरभरा", "चना"),
    "pomegranate": ("डाळिंब", "अनार"),
    "banana": ("केळी", "केला"),
    "turmeric": ("हळद", "हल्दी"),
    "groundnut": ("भुईमूग", "मूंगफली"),
}
CROPS_TRAIN = ["cotton", "soybean", "onion", "tomato", "wheat", "sugarcane", "chilli", "gram"]
CROPS_TEST = ["pomegranate", "banana", "turmeric", "groundnut"]

# (template, urgent, asks_dose). "{crop}" marks templates that name a crop.
TRAIN_T = {
    "mr": {
        "pest": [("{crop} पिकावर कीड पडली आहे, काय करावे?", False, False),
                 ("{crop} पिकाची पाने पिवळी पडत आहेत, हा कोणता रोग आहे?", False, False),
                 ("{crop} पिकावर अळी आहे आणि पूर्ण पीक खराब होत आहे, लवकर सांगा.", True, False),
                 ("{crop} पिकावर कोणते औषध किती प्रमाणात फवारावे?", False, True)],
        "fertiliser": [("{crop} पिकासाठी कोणते खत द्यावे?", False, False),
                       ("{crop} पिकाला युरिया किती टाकावा?", False, True)],
        "irrigation": [("{crop} पिकाला पाणी कधी द्यावे?", False, False),
                       ("विहिरीचे पाणी कमी आहे आणि {crop} पीक सुकत आहे, तातडीने मदत हवी.", True, False)],
        "weather": [("उद्या पाऊस पडेल का?", False, False),
                    ("या आठवड्यात हवामान कसे राहील?", False, False)],
        "price": [("{crop} पिकाचा आजचा बाजारभाव काय आहे?", False, False),
                  ("बाजारात {crop} पिकाला सध्या काय दर मिळतो?", False, False)],
        "scheme": [("पीक विमा योजनेसाठी अर्ज कसा करावा?", False, False),
                   ("ठिबक सिंचन अनुदान कोणाला मिळते?", False, False)],
        "other": [("नमस्कार, तुम्ही कोण बोलत आहात?", False, False),
                  ("धन्यवाद, माहिती मिळाली.", False, False)],
    },
    "hi": {
        "pest": [("{crop} की फसल में कीड़े लग गए हैं, क्या करें?", False, False),
                 ("{crop} की फसल के पत्ते पीले पड़ रहे हैं, यह कौन सा रोग है?", False, False),
                 ("{crop} की फसल में इल्ली है और पूरी फसल खराब हो रही है, जल्दी बताइए।", True, False),
                 ("{crop} की फसल पर कौन सी दवा कितनी मात्रा में छिड़कें?", False, True)],
        "fertiliser": [("{crop} की फसल के लिए कौन सी खाद डालें?", False, False),
                       ("{crop} की फसल में यूरिया कितना डालें?", False, True)],
        "irrigation": [("{crop} की फसल को पानी कब देना चाहिए?", False, False),
                       ("कुएं में पानी कम है और {crop} की फसल सूख रही है, तुरंत मदद चाहिए।", True, False)],
        "weather": [("क्या कल बारिश होगी?", False, False),
                    ("इस हफ्ते मौसम कैसा रहेगा?", False, False)],
        "price": [("{crop} का आज का मंडी भाव क्या है?", False, False),
                  ("मंडी में {crop} का अभी क्या रेट मिल रहा है?", False, False)],
        "scheme": [("फसल बीमा योजना के लिए आवेदन कैसे करें?", False, False),
                   ("ड्रिप सिंचाई की सब्सिडी किसको मिलती है?", False, False)],
        "other": [("नमस्ते, आप कौन बोल रहे हैं?", False, False),
                  ("धन्यवाद, जानकारी मिल गई।", False, False)],
    },
}

TEST_T = {
    "mr": {
        "pest": [("आमच्या {crop} वर पांढरी माशी दिसते आहे.", False, False),
                 ("{crop} ची झाडे एकदम मरायला लागली आहेत, आजच उपाय सांगा.", True, False),
                 ("{crop} साठी कीटकनाशक किती मिली घ्यावे?", False, True)],
        "fertiliser": [("{crop} ची वाढ खुंटली आहे, कोणती अन्नद्रव्ये द्यावीत?", False, False),
                       ("एकरी {crop} ला डीएपी किती किलो लागेल?", False, True)],
        "irrigation": [("{crop} ला ठिबकने दिवसातून किती वेळ भिजवावे?", False, False)],
        "weather": [("पुढचे दोन दिवस ढगाळ राहणार का?", False, False)],
        "price": [("{crop} विकायचा आहे, क्विंटलला किती मिळतील?", False, False)],
        "scheme": [("शेततळ्यासाठी सरकारी मदत मिळते का?", False, False)],
        "other": [("हा फोन कोणाचा आहे?", False, False)],
    },
    "hi": {
        "pest": [("हमारे {crop} पर सफेद मक्खी दिख रही है।", False, False),
                 ("{crop} के पौधे अचानक मरने लगे हैं, आज ही उपाय बताइए।", True, False),
                 ("{crop} के लिए कीटनाशक कितने मिली लें?", False, True)],
        "fertiliser": [("{crop} की बढ़वार रुक गई है, कौन से पोषक तत्व दें?", False, False),
                       ("एक एकड़ {crop} में डीएपी कितने किलो लगेगा?", False, True)],
        "irrigation": [("{crop} में ड्रिप दिन में कितनी देर चलाएं?", False, False)],
        "weather": [("अगले दो दिन बादल रहेंगे क्या?", False, False)],
        "price": [("{crop} बेचना है, क्विंटल के कितने मिलेंगे?", False, False)],
        "scheme": [("खेत तालाब के लिए सरकारी मदद मिलती है क्या?", False, False)],
        "other": [("यह किसका नंबर है?", False, False)],
    },
}


def make_split(templates: dict, crops: list, seed: int, per_template: int = 4) -> list:
    """Each template is filled with up to per_template different crops; a template with no crop gives one row."""
    rng = random.Random(seed)
    rows = []
    for li, lang in enumerate(("mr", "hi")):
        for topic in TOPICS:
            for template, urgent, asks_dose in templates[lang][topic]:
                picked = rng.sample(crops, min(per_template, len(crops))) if "{crop}" in template else [None]
                for crop in picked:
                    text = template.format(crop=CROPS[crop][li]) if crop else template
                    rows.append({"text": text, "lang": lang, "topic": topic, "crop": crop,
                                 "urgent": urgent, "asks_dose": asks_dose})
    rng.shuffle(rows)
    return rows


EXTRA_FILE = Path(__file__).with_name("extra_templates.json")


def build_all() -> dict:
    """train also uses the extra templates, which were written without sight of the test sets; the two test splits
    do not use them, so their rows stay as before. An extra row that repeats a test query is dropped."""
    test = {
        "test_iid": make_split(TRAIN_T, CROPS_TEST, seed=2),
        "test_ood": make_split(TEST_T, CROPS_TEST, seed=3),
    }
    train = make_split(TRAIN_T, CROPS_TRAIN, seed=1)
    if EXTRA_FILE.is_file():
        extra = json.loads(EXTRA_FILE.read_text(encoding="utf-8"))
        seen = {r["text"] for r in train} | {r["text"] for rows in test.values() for r in rows}
        for row in make_split(extra, CROPS_TRAIN, seed=4):
            if row["text"] not in seen:
                seen.add(row["text"])
                train.append(row)
    return {"train": train, **test}


def write_all(folder: Path) -> dict:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    data = build_all()
    for name, rows in data.items():
        with open(folder / f"{name}.jsonl", "w", encoding="utf-8") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    return data
