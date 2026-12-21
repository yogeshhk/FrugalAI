# Model of the Day: LinkedIn drafts

One post a day from Monday 4 January 2027, in the order below (twelve models, so Monday 4 to Friday 15 January if run
daily). Facts are from each model's Hugging Face card and from the Ollama library, read on 2026-12-18; sizes, licences
and commands change, so re-check each card the evening before posting. "Not stated" means the card does not say.
No post claims a benchmark: only the models marked with an asterisk in the book's Models to Try list were used
in the book. Run time on your own machine will differ.

## Constant footer (same in every post)

Three pictures on every post, in this order (copy them to the Desktop once): the purple cover
`FrugalAI_kindle_cover.jpg`, then `QR_FrugalAI_Amazon_Com.png` (Amazon.com), then
`QR_FrugalAI_Amazon_India.png` (Amazon.in), all in this folder.

---

Model of the Day is a daily pick from the Models to Try list in my Kindle ebook, Frugal AI: Small Is Beautiful (ebook
only, no paperback).
Amazon.com (global): https://www.amazon.com/dp/B0HWZPH9N1
Amazon.in (India): https://www.amazon.in/dp/B0HWZPH9N1
Or scan the QR codes in the pictures: the first is for Amazon.com, the second for Amazon.in.
#FrugalAI #SmallLanguageModels #LocalAI #ModelOfTheDay

---

## Day 1: Qwen3 1.7B

Model of the Day: Qwen3 1.7B

Who: the Qwen team at Alibaba.
Size: 1.7 billion weights. Context: 32,768 tokens. Languages: 100+ listed on the card. Licence: Apache 2.0, no access form.
Good for: general chat, reasoning and tool calling. It can switch between a thinking mode and a plain mode.
Why it is on my list: a small model that handles tool calls is the base of the workflow projects in the book.

Get it: https://huggingface.co/Qwen/Qwen3-1.7B
Run it with Ollama (1.4 GB download): ollama pull qwen3:1.7b
Or with Python: pip install -U transformers, then AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-1.7B", torch_dtype="auto", device_map="auto").
Watch out: it needs transformers 4.51 or newer, and the card says not to use greedy decoding in thinking mode.

## Day 2: Gemma 3 270M

Model of the Day: Gemma 3 270M

Who: Google DeepMind.
Size: 270 million weights. Context: 32K tokens. Languages: over 140 in the training data. Licence: Gemma terms of use, and you must accept them on Hugging Face before downloading.
Good for: text generation, summaries and question answering in places with very little memory. The best use is a narrow job after fine-tuning.

Get it: https://huggingface.co/google/gemma-3-270m-it
Run it with Ollama (292 MB): ollama pull gemma3:270m
Or with Python: pip install -U transformers accelerate, then AutoModelForCausalLM.from_pretrained("google/gemma-3-270m-it", device_map="auto"). The card itself has no run snippet; this line is from the Hugging Face page widget.
Watch out: the card says the safety testing used English prompts only.

## Day 3: Llama 3.2 1B

Model of the Day: Llama 3.2 1B Instruct

Who: Meta.
Size: 1.23 billion weights. Context: 128K tokens. Languages: eight officially supported, including Hindi, English, German, French, Italian, Portuguese, Spanish and Thai. Licence: Llama 3.2 Community Licence, and you must accept it on Hugging Face first.
Good for: assistant-style chat, summaries and knowledge retrieval on phones and small boards.

Get it: https://huggingface.co/meta-llama/Llama-3.2-1B-Instruct
Run it with Ollama (1.3 GB): ollama pull llama3.2:1b
Or with Python: pip install --upgrade transformers, then pipeline("text-generation", model="meta-llama/Llama-3.2-1B-Instruct", device_map="auto").
Watch out: it is not under an open-source licence. Read the Community Licence before using it in a product.

## Day 4: SmolLM3 3B

Model of the Day: SmolLM3 3B

Who: Hugging Face.
Size: 3 billion weights. Context: 64K tokens, up to 128K with extra settings. Languages: six natively (English, French, Spanish, German, Italian, Portuguese). Licence: Apache 2.0, no access form.
Good for: chat and long documents. It is fully open: weights and training details are published.

Get it: https://huggingface.co/HuggingFaceTB/SmolLM3-3B
Run it with Python: pip install -U transformers (version 4.53 or newer), then AutoModelForCausalLM.from_pretrained("HuggingFaceTB/SmolLM3-3B").
Watch out: I did not find it in the Ollama library on the day I checked. Indian languages are not among its native ones.

## Day 5: Dhir 2B

Model of the Day: Dhir 2B

Who: ZenteiQ, Bengaluru.
Size: 2.03 billion weights. Context: 16,384 tokens. Languages: 11, English, Hindi, Marathi, Gujarati, Tamil, Bengali, Kannada, Malayalam, Odia, Punjabi and Telugu. Licence: Apache 2.0, no access form.
Good for: question answering over documents in Indian languages, with native tool calling, small enough for a laptop.

Get it: https://huggingface.co/zenteiq-ai/Dhir-2B
Quantised files for llama.cpp: https://huggingface.co/zenteiq-ai/Dhir-2B-GGUF (the 4-bit file is 1.3 GB).
Run it with Python: AutoModelForCausalLM.from_pretrained("zenteiq-ai/Dhir-2B", torch_dtype=torch.bfloat16, device_map="auto", trust_remote_code=True).
Watch out: it needs trust_remote_code=True, thinking mode is not supported in this release, and the GGUF card says to build llama.cpp from ZenteiQ's own branch until support is merged upstream. LM Studio could not load it when I tried; the repository has a recipe.

## Day 6: IndicConformer 600M

Model of the Day: IndicConformer 600M

Who: AI4Bharat.
Size: 600 million weights. It turns speech into text, in all 22 official Indian languages. Licence: MIT, and you must agree to share your Hugging Face information to download it.
Good for: the first step of a voice app. In the book it is the ear of the voice-to-form project.

Get it: https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual
Install: pip install transformers torchaudio onnxruntime onnx, then AutoModel.from_pretrained("ai4bharat/indic-conformer-600m-multilingual", trust_remote_code=True), and call model(wav, "mr", "ctc") for Marathi (use "hi" for Hindi).
Watch out: the card now recommends a newer model, Indic-Transcribe, which I have not tested.

## Day 7: nomic-embed-text v1.5

Model of the Day: nomic-embed-text v1.5

Who: Nomic AI.
Size: about 0.1 billion weights. Context: past 2048 tokens (the card's results use 8192). Licence: Apache 2.0, no access form.
Good for: search by meaning. It turns text into numbers so that a question can find the notes closest to it. It is the search half of the question-answering projects.

Get it: https://huggingface.co/nomic-ai/nomic-embed-text-v1.5
Run it with Ollama (274 MB): ollama pull nomic-embed-text
Or with Python: pip install sentence-transformers, then SentenceTransformer("nomic-ai/nomic-embed-text-v1.5").
Watch out: put a prefix on the text, search_document: for notes and search_query: for questions, or the results get worse.

## Day 8: Qwen3 0.6B

Model of the Day: Qwen3 0.6B

Who: the Qwen team at Alibaba.
Size: 0.6 billion weights. Context: 32,768 tokens. Languages: 100+ listed on the card. Licence: Apache 2.0.
Good for: chat on very old machines. It is the smallest member of the family I list.

Get it: https://huggingface.co/Qwen/Qwen3-0.6B
Run it with Ollama (523 MB): ollama pull qwen3:0.6b
Or with Python: the same lines as for Qwen3 1.7B, with "Qwen/Qwen3-0.6B".
Watch out: the same version rule applies, transformers 4.51 or newer. A model this small makes more mistakes, so check its answers.

## Day 9: Gemma 2 2B

Model of the Day: Gemma 2 2B instruct

Who: Google.
Size: the Hugging Face page lists it at about 2.6 billion weights counting everything. Languages: English on the card. Licence: Gemma terms of use, accepted on Hugging Face before download.
Good for: text generation, question answering, summaries and reasoning on a laptop. The card does not state a context length.
Why it is on my list: it is the model behind the file-size chart in the book, where one file shrinks from about 10 GB to under 2 GB at four bits.

Get it: https://huggingface.co/google/gemma-2-2b-it
Run it with Ollama (1.6 GB): ollama pull gemma2:2b
Or with Python: pip install -U transformers, then pipeline("text-generation", model="google/gemma-2-2b-it").
Watch out: like every language model, it can state wrong or outdated facts.

## Day 10: Phi-4-mini

Model of the Day: Phi-4-mini instruct

Who: Microsoft.
Size: 3.8 billion weights. Context: 128K tokens. Languages: 23 listed, no Indian languages among them, and the card says training was mainly English. Licence: MIT, no access form.
Good for: reasoning, especially maths and logic, in memory-limited or delay-sensitive settings.

Get it: https://huggingface.co/microsoft/Phi-4-mini-instruct
Run it with Ollama (2.5 GB): ollama pull phi4-mini:3.8b
Or with Python: the card pins torch 2.5.1, transformers 4.49.0 and accelerate 1.3.0, then AutoModelForCausalLM.from_pretrained("microsoft/Phi-4-mini-instruct", device_map="auto", torch_dtype="auto", trust_remote_code=True).
Watch out: the card says languages other than English will do worse, and facts are limited by the model's size.

## Day 11: Param-1 2.9B

Model of the Day: Param-1 2.9B Instruct

Who: BharatGen, India.
Size: 2.9 billion weights. Languages: English and Hindi. Licence: Apache 2.0, with an access form on Hugging Face (the page says access is granted at once).
What it is: an early checkpoint of a bilingual model, for research, experiments and community fine-tuning.

Get it: https://huggingface.co/bharatgenai/Param-1-2.9B-Instruct
Run it with Python: AutoModelForCausalLM.from_pretrained("bharatgenai/Param-1-2.9B-Instruct", trust_remote_code=True, device_map="auto").
Watch out: the card says it has not had full fine-tuning, safety alignment or rigorous evaluation and must not be used in production. Its maximum position setting is 2048 tokens.

## Day 12: SmolLM2 135M

Model of the Day: SmolLM2 135M Instruct

Who: Hugging Face.
Size: 135 million weights, the smallest on my list. Languages: mainly English. Licence: Apache 2.0, no access form.
Good for: learning. It is small enough to fine-tune on a laptop processor in minutes, which is why the fine-tuning project in the book uses it.

Get it: https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct
Run it with Ollama (271 MB): ollama pull smollm2:135m
Or with Python: pip install transformers, then AutoModelForCausalLM.from_pretrained("HuggingFaceTB/SmolLM2-135M-Instruct").
Watch out: it is not a general assistant. Expect it to need fine-tuning for a real job, and check its facts.
