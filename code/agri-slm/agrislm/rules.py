"""The keyword baseline every model has to beat, and the dose check that always runs in code.

The topic and urgency keywords come from the training templates only; do not add words to make test_ood pass.
"""

import re

from .data import CROPS

# First match wins, so the more specific topics come first.
TOPIC_WORDS = [
    ("scheme", ["योजन", "अनुदान", "सब्सिडी", "अर्ज", "आवेदन"]),
    ("price", ["भाव", "दर ", "रेट"]),
    ("weather", ["पाऊस", "हवामान", "बारिश", "मौसम"]),
    ("fertiliser", ["खत", "युरिया", "खाद", "यूरिया"]),
    ("irrigation", ["पाणी", "पानी"]),
    ("pest", ["कीड", "कीड़े", "रोग", "अळी", "इल्ली", "औषध", "दवा", "पिवळी", "पीले"]),
]
URGENT_WORDS = ["लवकर", "तातडी", "जल्दी", "तुरंत"]

# A dose question: a "how much" word together with a farm input. This is a safety check, so it also lists words that
# are not in the training templates, and it is applied to every engine's answer.
HOW_MUCH = ["किती", "कितना", "कितनी", "कितने", "प्रमाण", "मात्रा", "डोस", "खुराक"]
INPUT_WORDS = ["औषध", "कीटकनाशक", "तणनाशक", "बुरशीनाशक", "खत", "युरिया", "डीएपी", "फवार",
               "दवा", "कीटनाशक", "खरपतवार", "फफूंदनाशक", "खाद", "यूरिया", "छिड़क",
               "ग्रॅम", "ग्राम", "मिली", "पोटॅश", "पोटाश"]
# These words make a dose question on their own.
DOSE_WORDS = ["डोस", "खुराक"]


def find_crop(text: str):
    for crop, names in CROPS.items():
        # The name must start a word (a suffix may follow): the Marathi word for sugarcane is inside the word for rain.
        if any(re.search(r"(?<![\u0900-\u097F])" + name, text) for name in names):
            return crop
    return None


def asks_dose(text: str) -> bool:
    if any(w in text for w in DOSE_WORDS):
        return True
    return any(w in text for w in HOW_MUCH) and any(w in text for w in INPUT_WORDS)


def parse(text: str) -> dict:
    topic = next((t for t, words in TOPIC_WORDS if any(w in text for w in words)), "other")
    return {"topic": topic, "crop": find_crop(text), "urgent": any(w in text for w in URGENT_WORDS),
            "asks_dose": asks_dose(text)}
