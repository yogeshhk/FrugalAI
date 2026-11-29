# PodGen

Converts any document into a two-person Hinglish podcast conversation between
Bunty and Bubly, then synthesises it into MP3, SRT subtitles, a title card,
and an MP4 with soft subtitles.

## Files

- `document_loader.py`, extracts plain text from a string, PDF, or DOCX (also
  handles Streamlit `UploadedFile` objects).
- `script_generator.py`, runs Hinglish-translated content through an LLM to
  produce a structured `[{"speaker": "Bunty"|"Bubly", "text": str}, ...]`
  dialogue, using the persona/slang rules from `data/slangs/<language>.yaml`.
- `audio_generator.py`, synthesises each turn with edge-tts, merges the
  segments with pydub, writes an SRT alongside the MP3, generates a Pillow
  title card, and wraps everything into an MP4 via ffmpeg.
- `streamlit_page.py`, the PodGen tab of the unified Streamlit app
  (`src/app.py`): paste-or-upload input, a 4-step generation status flow, and
  script/audio download buttons.
- `test_podgen.py`, unit tests; all external calls (edge-tts, pydub, PIL) are
  mocked, so no API keys or audio hardware are required to run them.

## Pipeline

```
Document → DocumentLoader → preprocess_for_translation() + DocGen pipeline
         → PodcastScriptGenerator → AudioGenerator → MP3 + SRT + PNG + MP4
```

See the root `README.md` ("PodGen, Podcast Generation Architecture") and
`CLAUDE.md` for the full architecture diagram and usage examples.
