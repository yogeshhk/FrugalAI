# Project: Inglish, technical English to Hindi and Marathi

> Status: built: yes | measured: no (translation quality on a small local model is not measured) | reviewed-by-author: no
> | needs LM Studio: yes, or a `.gguf` file; the tests do not

Translates technical English into code-mixed Hindi or Marathi, the way people actually say it ("for loop array ke upar
iterate karta hai"), and turns a document into a two-person podcast. Plain code protects the technical terms; a local
small model translates the rest.

Machine translation tends to translate the terms too, and the meaning is lost:

![Google Translate mistranslating a technical sentence](media/GoogleTranslate_class4membervariables.jpg)
*Image file: media/GoogleTranslate_class4membervariables.jpg*

## How it works

| Step | Done by |
|------|---------|
| Flatten bullet and labelled lists into prose | plain code (`shared/utils.py`) |
| Find technical terms in a domain glossary and put them in `[brackets]` | plain code (`docgen/term_extractor.py`) |
| Translate everything outside the brackets, into Roman and Devanagari | the local model (`docgen/translator.py`) |
| PodGen: write a dialogue between Bunty (learner) and Bubly (explainer) | the local model (`podgen/script_generator.py`) |
| PodGen: audio and subtitles (optional, **online**) | edge-tts, pydub (`podgen/audio_generator.py`) |

## Run it

From `code/inglish/`, with LM Studio serving Qwen3 1.7B:

```bash
conda create -n frugalai-inglish python=3.10
conda activate frugalai-inglish
python -m pip install -r src/requirements.txt
streamlit run src/app.py --server.address localhost
python -m pytest src -q                  # offline, no model
python src/docgen/baseline_benchmark.py --dataset src/data/datasets/eval/programming_eval.json --domain programming
```

The last command scores term guarding alone, with no model.

The model is chosen in one place, `config.yaml`: `http` (an OpenAI-compatible server on this machine), `llama_cpp` (a
`.gguf` file inside the program) or `fake` (tests). No cloud provider or API key is used.

From Python, with `src/` on the path:

```python
from docgen.pipeline import InglishtranslationPipeline, TranslationConfig

pipeline = InglishtranslationPipeline(TranslationConfig(domain="programming", target_language="hi"))  # or "mr"
result = pipeline.translate("The for loop iterates over the array of integers.")
print(result["intermediate_bracketed"], result["hinglish_roman"], result["hinglish_devanagari"])
```

## Audio needs the internet

Text stays on this machine. The audio step does not: edge-tts is Microsoft's online speech service, so the script is
sent to it. It is off by default, and the page then refuses every connection that is not to this machine. To use it,
set `audio.online_tts: true` in `config.yaml` and install the `ffmpeg` program. No offline voice has been wired in yet.

A sample episode, "Python Generators", made with the audio step (the model that wrote its script is not recorded):
[MP3](media/python_generators_12042026.mp3), [MP4 with subtitles](media/python_generators_12042026.mp4),
[subtitles](media/python_generators_12042026.srt).

![Title card of the sample episode](media/python_generators_12042026_card.png)
*Image file: media/python_generators_12042026_card.png*

## Results

**Translation quality with a small local model has not been measured.**

## Extend

- **Domain:** add `src/data/glossaries/<domain>.yaml` with `terms` (single words) and `compound_terms` (phrases); see
  [the glossary notes](src/data/glossaries/README.md). Include plurals, and only words people say in English while
  speaking the target language.
- **Language:** copy `src/data/slangs/hindi.yaml` (speaker personas, voices, slang, prompt template) and adapt it. A new
  language also needs its name and examples in `docgen/translator.py`, and an entry in the page's language list.

## Limits

- Only Hindi and Marathi; glossaries for programming, physics and finance.
- A term missing from the glossary gets translated.
- The model is asked to keep the bracketed terms; the code only warns when it does not.
- Nobody has checked the output of a small model for naturalness or correctness.

Ideas to build next: [docs/ideas.md](../../docs/ideas.md).
