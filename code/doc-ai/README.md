# Project: doc-ai (document understanding, fully local)

> Status: built: no | measured: no | reviewed-by-author: no | needs LM Studio: not decided

Requirements only. Nothing is downloaded and no code exists yet. This README records the requirement, the candidate
models found so far and the order of work. Model facts below were read from each model card or repository on
2026-11-29; anything not on the card is marked "to verify".

One sentence: read a scanned or photographed page (printed or handwritten, English mixed with Indian languages, any
layout, noisy) and turn it into checked, structured data on an ordinary machine with no cloud call.

## Why this project
The other projects start from text (notes, a PDF with a text layer, speech). A large share of real work in India
starts from paper: forms, claims, passbooks, KYC copies, prescriptions, land records, archive pages. Banks, insurers,
government offices and archives cannot send these pages to a cloud API (privacy, cost, connectivity). A small vision
model that runs locally fills that gap, and it is a fourth approach next to RAG (wiki-rag, quantum-wiki), fine-tuning
(finetune-slm), workflow agents (workflow-agent) and speech forms (voice-form).

## Requirement (author, 2026-11-29)
Input
- Scans and phone photos: skewed, blurred, low light, stamps, folds, low resolution.
- Printed and handwritten text, often mixed on one page (a printed form filled by hand).
- English mixed with Indian languages on one page (Devanagari for Hindi and Marathi first; other scripts later).
- Any layout: multi-column pages, forms with boxes, tables (with merged cells), charts, stamps and signatures,
  headers and footers.

Output
- Reading-order text per page, with the script or language of each block where the model gives it.
- Layout blocks (heading, paragraph, table, chart, form field, stamp, signature) with boxes.
- Tables as HTML or Markdown with merged cells kept; charts turned into a table where possible.
- For a named document type, the fields of that type (for example account number, IFSC, policy number, claim date,
  amount) as JSON, each with the page region it came from and a confidence, and a human confirm step before save.

Hard constraints
- Completely local. No feature may need a cloud call at runtime (repo rule). The offline guard
  (`frugalai_common.netguard`) is on in every page.
- Fits the hardware the repo targets: no large GPU. A model needing about 24 GB of GPU memory is out of scope.
- Config driven. The engine, the languages, the document type and its fields are chosen in `config.yaml`, never in
  code. A new use case is a new profile, not a new program.
- Documents carry personal data: nothing is logged or cached outside the project's ignored `data/` folder, and the
  sample set in the repo must be synthetic or openly licensed.

## Use cases as profiles
Each is a profile in `config.yaml`; the same core runs them all.
- Bank: KYC copies, account-opening forms, cheques, passbook pages, handwritten deposit slips.
- Insurance: claim forms, hospital bills and discharge summaries (health content: decision support only, follow
  `docs/safety.md`), policy schedules.
- Government and office: application forms, certificates, land records (7/12 extracts), notices in Marathi or Hindi.
- Archives: Modi script documents. Modi is one profile, not the project. Background: `docs/landscape.md` (Modi
  script transliteration) and the Modi idea in `docs/ideas.md`. The MODI-HChar dataset is research use only, no
  redistribution, so it never enters this repo.
- Generic: any page to Markdown plus tables, no fields.

## Shape (planned, same as every project)
- One core class (`doc_ai/core.py`, `DocReader`) takes page images and a profile and returns blocks, tables and
  fields. It never imports a UI.
- Stages, each swappable in config:
  1. Pre-process (plain code: deskew, crop, contrast, PDF to images, page splitting).
  2. Read the page (an OCR or VLM engine: blocks, reading order, tables).
  3. Extract fields (a small language model through `frugalai_common.chat.make_chat`, which must quote the text it
     used, as voice-form does; plain code checks formats such as IFSC, PAN, dates and amounts).
  4. Confirm (the page shows each field beside its image crop; the user accepts or edits).
- Pages: Streamlit `app.py` and Flet `app_flet.py`, as in the other projects.

Config sketch (not final):

```yaml
engine: paddleocr_vl        # paddleocr_vl | surya | indra | tesseract | fake
languages: [en, hi, mr]
profile: bank_deposit_slip  # one of profiles/*.yaml
chat:
  kind: http                # http | llama_cpp | fake (field extraction only)
preprocess:
  deskew: true
  max_side_px: 2000
```

A profile file names the document type, its fields, a format rule per field and the prompt for extraction.

## Candidate models (read 2026-11-29, none downloaded or tried)
Licence matters here: banks and insurers are commercial users, so a weights licence with a revenue limit rules a
model out for them even if it is fine for a student demo.

| Model | Size | Licence (weights) | Indian languages | Layout, tables, charts | Notes |
|---|---|---|---|---|---|
| [PaddleOCR-VL-1.6](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6) | 0.9B (ERNIE-4.5-0.3B language model; card metadata says 1.0B) | Apache-2.0 | The 1.6 report ([arXiv 2606.03264](https://arxiv.org/abs/2606.03264)) names no Indian language, only "multilingual" and "rare scripts"; the 1.0 report ([arXiv 2510.14528](https://arxiv.org/abs/2510.14528)) lists Hindi and Marathi in its Devanagari group. Devanagari in 1.6 is untested until we run it. | layout, text, tables, formulas, charts, seals | First choice: small, open licence, full layout. Handwriting: the 1.6 report evaluates Chinese and English handwriting only. GGUF: the PaddlePaddle organisation publishes [PaddleOCR-VL-1.6-GGUF](https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.6-GGUF) (Apache-2.0, model file plus an `mmproj` vision file); the card gives llama.cpp `llama-server` and Ollama commands, lists LM Studio as a local app, and runs inside PaddleOCR with `--vl_rec_backend llama-cpp-server`. It credits llama.cpp PR 18825, which the card says covers 1.5 and 1.0; 1.6 support is to verify when we load it. |
| [Surya 2.5](https://github.com/datalab-to/surya) | 689M | Modified OpenRAIL-M: free for research, personal use and startups under 5M USD funding or revenue | 91 languages; its [multilingual table](https://github.com/datalab-to/surya/blob/master/static/docs/multilingual.md) gives Marathi 68.0 percent and Hindi 67.6 percent pass rate (overall 74.9 percent; the page does not define a pass) | layout, tables as HTML with merged cells, math | Runs on CPU through llama.cpp (the repo builds a GGUF). Licence rules out banks and insurers without a paid licence. Handwriting sent to the vendor's hosted model, so not covered locally. |
| [Indra OCR](https://github.com/datalab-to/indra) | very small ONNX model (repo says about 1M parameters, about 114 MB download) | Modified OpenRAIL-M, same revenue limit as Surya | Devanagari (Hindi, Marathi, Nepali), Bengali, Tamil, Telugu, Kannada, Malayalam, Gujarati, Gurmukhi, Odia | layout; tables as HTML, complex tables listed as a limit | CPU only, no PyTorch: the candidate for a Raspberry Pi or an old laptop. Handwritten forms supported; "cursive and faint pencil remain difficult". Windows not listed as tested. Not a VLM. |
| [granite-docling-258M](https://huggingface.co/ibm-granite/granite-docling-258M) | 258M | Apache-2.0 | English; Japanese, Arabic, Chinese experimental; no Indian language | layout, tables, charts to tables, formulas | Layout and table baseline for English pages only. Fits the Docling pipeline quantum-wiki already uses. |
| [dots.ocr](https://huggingface.co/rednote-hilab/dots.ocr) | card: 1.7B language model; metadata 3B | MIT | none named (an in-house "100 languages" benchmark, languages not listed) | page to Markdown, layout | Card examples need CUDA and flash-attention; community llama.cpp quantisations exist. Handwriting not stated. |
| [DeepSeek-OCR](https://huggingface.co/deepseek-ai/DeepSeek-OCR) | metadata 3B | MIT | none named (tag "multilingual") | page to Markdown | Card: tested on CUDA 11.8, "on NVIDIA GPUs"; community llama.cpp quantisations exist. Handwriting not stated. |
| [Nanonets-OCR2-3B](https://huggingface.co/nanonets/Nanonets-OCR2-3B) | name 3B, metadata 4B | none found: no licence tag, no licence line, no LICENSE file in the repo (checked 2026-11-29); base model Qwen/Qwen2.5-VL-3B-Instruct | none named ("English, Chinese, French, ... and many more") | page to Markdown, tables | The only one of the three whose card says it is "trained on handwritten documents across multiple languages". With no licence it cannot be used beyond private testing. |
| Tesseract with Hindi and Marathi data | small, classic OCR | Apache-2.0 (to verify for the trained data used) | Hindi, Marathi | none built in | The plain baseline every result is compared against. |

Ruled out
- Patram (BharatGen, [Patram-7B-Instruct](https://huggingface.co/bharatgenai/patram-7b-instruct)): Apache-2.0 and
  good at tables and charts, but 7B (card metadata 8B), and its card says English only with "Indian language support
  upcoming". Too large for the target hardware and no Indian languages yet. Released versions on the card: 1.0
  (2025-06-02), 1.1 (2025-08-08), 1.2 (2026-02-17). No "Patram 1.5" on the card or in news search on 2026-11-29.
  Watch for an Indic release or a smaller variant.
- Sarvam Vision: 3B, Indian-language document model, but offered only through Sarvam's API; no downloadable weights
  on its Hugging Face organisation on 2026-11-29. Fails the offline rule.
- Chandra (Datalab), olmOCR-2, Qwen3-VL 8B and similar: 8B to 9B, too large; Chandra also carries a restricted licence.

Handwritten Hindi and Marathi (searched 2026-11-29)
- [HindiOCR-VLM](https://hindiocr-vlm.github.io/) (CVIT, IIIT Hyderabad): a vision-language model fine-tuned for
  Hindi from an unnamed Chinese and English document model. Its page gives handwritten Hindi WRR 75.21 and CRR 89.78
  (developer's own table; Google OCR 73.27 and 80.88 on the same table). Weights sit in a Google Drive folder. Its
  code repository ([shaoncvit/Hindi_Ocr_2.0](https://github.com/shaoncvit/Hindi_Ocr_2.0), read 2026-11-29) has no
  LICENSE file and no licence section, fine-tunes stepfun-ai/GOT-OCR2_0, and states no parameter count and no Marathi
  result. Without a licence it is not a candidate; it would need the authors' permission.
- The national NLTM OCR programme ([ilocr.iiit.ac.in](https://ilocr.iiit.ac.in/)) lists handwritten Marathi and Hindi
  recognition, but as hosted APIs; not read further, and an API fails the offline rule unless weights are released.

Still not found: a small open model, with a clear licence, that has verified handwritten Marathi results. Mixed
handwriting stays the open risk of this project.

## Evaluation (planned)
- [sarvamai/indic-ocr-bench](https://huggingface.co/datasets/sarvamai/indic-ocr-bench): Apache-2.0, 22 scheduled
  languages plus English, text-block crops of printed pages, CER and WER scorer included (228 Hindi and 300 Marathi
  samples). Printed text only; no handwriting, tables or layout.
- A small synthetic set per profile (forms filled by hand with invented data), written for this repo, with field-level
  answers. Kept apart: one set to tune prompts on, one held out.
- Report per engine: CER and WER on printed Indic, field accuracy per profile, table structure match, pages per
  minute and peak RAM on a named device. Tesseract is the baseline on every row. No number appears until a script
  produced it.

## Limits and safety
- Handwriting in Indian languages is unproven for every small candidate above.
- A model that reads a number wrong on a bank or claim form does harm; the confirm step is required, never optional.
- Health documents (bills, discharge summaries): decision support only, see `docs/safety.md`.
- Check the legal position of each weights licence before any use by a bank or insurer.
