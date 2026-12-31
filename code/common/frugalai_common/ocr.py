"""Printed text from a photograph, offline, with EasyOCR (Apache 2.0). Marathi, Hindi and English.

EasyOCR fetches its detector and reader weights once, into ~/.EasyOCR:   python -m frugalai_common.ocr download
After that nothing is downloaded: reading a page never touches the network.
"""

import sys
from dataclasses import dataclass
from functools import lru_cache
from typing import List


@dataclass
class Line:
    text: str
    confidence: float   # 0 to 100, the lowest of the pieces on the line, as EasyOCR reports them


@lru_cache(maxsize=2)
def _reader(langs: tuple, download: bool = False):
    try:
        import easyocr
    except ImportError as err:
        raise RuntimeError("easyocr is not installed; see the project's environment.yml") from err
    return easyocr.Reader(list(langs), gpu=False, download_enabled=download, verbose=False)


def download(lang: str = "mr+en") -> None:
    """The one step that needs the internet."""
    _reader(tuple(lang.split("+")), download=True)


def group(boxes) -> List[Line]:
    """EasyOCR's pieces [(corner points, text, 0..1), ...] put back into lines, top to bottom, left to right."""
    pieces = []
    for points, text, confidence in boxes:
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        pieces.append(((min(ys) + max(ys)) / 2, max(ys) - min(ys), min(xs), text, confidence))
    rows = []
    for piece in sorted(pieces):
        if rows and piece[0] - rows[-1][-1][0] < 0.6 * piece[1]:
            rows[-1].append(piece)
        else:
            rows.append([piece])
    return [Line(" ".join(p[3] for p in sorted(row, key=lambda p: p[2])), 100 * min(p[4] for p in row))
            for row in rows]


def read_lines(image, lang: str = "mr+en") -> List[Line]:
    """The lines of a page. `image` is a path or a PIL image. A tilted page may split or mix its lines."""
    import numpy as np
    from PIL import Image, ImageOps

    if not isinstance(image, Image.Image):
        image = Image.open(image)
    image = ImageOps.exif_transpose(image).convert("L")      # a phone photo is often stored rotated
    if image.width > 2000:                                   # a camera picture: smaller is faster and reads as well
        image = image.resize((2000, round(image.height * 2000 / image.width)))
    return group(_reader(tuple(lang.split("+"))).readtext(np.array(image)))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["download"]:
        download()
    else:
        for one in read_lines(sys.argv[1]):
            print("%3.0f  %s" % (one.confidence, one.text))
