# photo-form (unfinished, parked)

A photograph of a printed bill or form to a checked record: printed "label: value" lines fill the fields, and
voice-form's dialogue asks in Marathi for what is missing or unclear.

**State:** only the logic from text lines to fields is tested, on typed lines
(`python -m pytest code/photo-form -q`). Reading a picture has not been run, so there are no accuracy figures, for
print or for handwriting.

To finish: run `python make_samples.py --score` from this folder (made-up sample pages, Windows fonts). It needs
`easyocr` (Apache 2.0) and its Devanagari weights, about 215 MB, fetched once by
`python -m frugalai_common.ocr download`.
