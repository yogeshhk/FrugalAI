"""Cut the demo screenshots down to the part a slide is about, so the text can be read from a room.

Reads images/frugal_*_flet_*.png and writes *_crop.png beside them; the originals are not changed.
Boxes are (left, top, right, bottom) in pixels of the screenshots taken on 2026-11-22: after re-recording,
check the crops by eye.

    python _scripts/crop_shots.py
"""
from pathlib import Path

from PIL import Image

IMAGES = Path(__file__).resolve().parent.parent / "images"


def stack(name, boxes, gap=16, pad=12):
    """Cut the boxes out of one screenshot and put them one under the other, left aligned."""
    shot = Image.open(IMAGES / (name + ".png")).convert("RGBA")   # Flet shots can have a transparent background
    src = Image.alpha_composite(Image.new("RGBA", shot.size, "white"), shot).convert("RGB")
    parts = [src.crop(b) for b in boxes]
    width = max(p.width for p in parts) + 2 * pad
    height = sum(p.height for p in parts) + gap * (len(parts) - 1) + 2 * pad
    out = Image.new("RGB", (width, height), "white")
    y = pad
    for p in parts:
        out.paste(p, (pad, y))
        y += p.height + gap
    out.save(IMAGES / (name + "_crop.png"))
    print("%s_crop.png %d x %d" % (name, out.width, out.height))


# the input page (a Streamlit shot): form, language and microphone, without the side panel
stack("frugal_voice_start", [(380, 70, 1420, 580)])
# header, then the rows from age to weight (the name row's evidence is the whole sentence, too wide to read)
stack("frugal_voice_flet_filled", [(40, 165, 740, 200), (40, 296, 740, 756)])
# the filled rows, then the buttons and the "saved" line
stack("frugal_voice_flet_saved", [(40, 176, 740, 496), (20, 950, 1070, 1030)])
# the question, then the answer without RAG, then the answer with it
stack("frugal_rag_flet_passmark", [(0, 612, 1230, 668), (0, 686, 1230, 842), (1340, 686, 2676, 842)])
stack("frugal_rag_flet_title", [(0, 612, 1230, 668), (0, 686, 1230, 794), (1340, 686, 2676, 794)])
