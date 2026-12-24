"""Find the passage of the local documents that matches a query. BM25 on character trigrams, standard library only.

Trigrams are used because Marathi and Hindi words change their endings. The documents are Markdown files in
data/docs/, one passage per "## " heading. The files shipped here are made-up samples: replace them with official
documents whose licence allows the use. A passage is shown as it is written; nothing is generated from it.
"""

import math
import re
from collections import Counter
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "data" / "docs"


def grams(text: str) -> list:
    words = re.sub(r"[^\w\u0900-\u097F]+", " ", text.lower()).split()
    return [w[i:i + 3] for word in words for w in [f" {word} "] for i in range(len(w) - 2)]


def load(folder: Path = DOCS) -> list:
    passages = []
    for path in sorted(Path(folder).glob("*.md")):
        for block in re.split(r"(?m)^## ", path.read_text(encoding="utf-8"))[1:]:
            title, _, body = block.partition("\n")
            passages.append({"file": path.name, "title": title.strip(), "text": body.strip()})
    return passages


def search(query: str, passages: list, min_score: float = 6.0):
    """The best passage, or None when nothing matches well enough."""
    docs = [Counter(grams(p["title"] + " " + p["text"])) for p in passages]
    if not docs:
        return None
    mean = sum(sum(d.values()) for d in docs) / len(docs)
    best, best_score = None, min_score
    for passage, doc in zip(passages, docs):
        size = sum(doc.values())
        score = 0.0
        for gram in set(grams(query)):
            freq = doc[gram]
            if not freq:
                continue
            have = sum(1 for d in docs if gram in d)
            idf = math.log(1 + (len(docs) - have + 0.5) / (have + 0.5))
            score += idf * freq * 2.2 / (freq + 1.2 * (0.25 + 0.75 * size / mean))
        if score > best_score:
            best, best_score = passage, score
    return best
