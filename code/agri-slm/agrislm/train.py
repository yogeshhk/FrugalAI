"""LoRA fine-tuning of a very small model to fill the query fields, on a CPU, in a plain PyTorch loop.

It trains on the train split only; the test splits are never read here. The adapter is saved after every epoch, and
a run that was stopped carries on from the last finished epoch (the optimiser starts afresh there). LoraChat answers with the tuned model through the same chat() call as the other engines.

Needs torch, transformers and peft (see requirements-train.txt). The base model is downloaded once from Hugging Face.
"""

import json
import random
import time
from pathlib import Path

from .data import build_all

ROOT = Path(__file__).resolve().parent.parent
BASE = "unsloth/gemma-3-270m-it"
ADAPTER = ROOT / "adapters" / "gemma-270m"
INSTRUCTION = "Label the farmer's message. Reply with JSON: topic, crop, urgent, asks_dose."
TARGETS = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]


def target(row: dict) -> str:
    return json.dumps({k: row[k] for k in ("topic", "crop", "urgent", "asks_dose")}, separators=(",", ":"))


def prompt_ids(tok, text: str) -> list:
    messages = [{"role": "user", "content": INSTRUCTION + "\n" + text}]
    return tok.apply_chat_template(messages, add_generation_prompt=True, return_dict=True)["input_ids"]


def encode(tok, row: dict):
    """(input ids, labels). The loss is on the answer only (-100 elsewhere)."""
    prompt = prompt_ids(tok, row["text"])
    answer = tok.encode(target(row) + "<end_of_turn>", add_special_tokens=False)
    return prompt + answer, [-100] * len(prompt) + answer


def train(base: str = BASE, out: Path = ADAPTER, epochs: int = 6, lr: float = 5e-4, batch: int = 4,
          threads: int = 6, seed: int = 0, log=print) -> dict:
    import psutil
    import torch
    from peft import LoraConfig, PeftModel, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(threads)
    torch.manual_seed(seed)
    tok = AutoTokenizer.from_pretrained(base)
    model = AutoModelForCausalLM.from_pretrained(base, dtype=torch.float32, attn_implementation="eager")
    log_path = Path(out) / "train_log.json"
    done = json.loads(log_path.read_text(encoding="utf-8")) if log_path.is_file() else {}
    history = done.get("losses", []) if done.get("base") == base else []
    if history:
        model = PeftModel.from_pretrained(model, str(out), is_trainable=True)
        log(f"carrying on after epoch {len(history)}")
    else:
        model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
                                                 target_modules=TARGETS))
    examples = [encode(tok, row) for row in build_all()["train"]]
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    steps = epochs * -(-len(examples) // batch)
    schedule = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: max(0.1, 1 - s / steps))
    for _ in range(len(history) * -(-len(examples) // batch)):
        schedule.step()
    proc = psutil.Process()
    peak, seconds, start = done.get("peak_ram_gb", 0) * 1e9, done.get("seconds", 0), time.perf_counter()
    info = done
    model.train()
    for epoch in range(len(history), epochs):
        order = random.Random(seed * 1000 + epoch).sample(range(len(examples)), len(examples))
        total = 0.0
        for i in range(0, len(order), batch):
            chunk = [examples[j] for j in order[i:i + batch]]
            width = max(len(ids) for ids, _ in chunk)
            pad = tok.pad_token_id
            ids = torch.tensor([x + [pad] * (width - len(x)) for x, _ in chunk])
            mask = torch.tensor([[1] * len(x) + [0] * (width - len(x)) for x, _ in chunk])
            labels = torch.tensor([y + [-100] * (width - len(y)) for _, y in chunk])
            loss = model(input_ids=ids, attention_mask=mask, labels=labels).loss
            loss.backward()
            opt.step()
            schedule.step()
            opt.zero_grad()
            total += loss.item() * len(chunk)
            peak = max(peak, proc.memory_info().rss)
        history.append(round(total / len(examples), 4))
        model.save_pretrained(str(out))
        info = {"base": base, "examples": len(examples), "epochs": epoch + 1, "losses": history, "batch": batch,
                "threads": threads, "seconds": round(seconds + time.perf_counter() - start),
                "peak_ram_gb": round(peak / 1e9, 2), "date": time.strftime("%Y-%m-%d")}
        log_path.write_text(json.dumps(info, indent=1), encoding="utf-8")
        log(f"epoch {epoch + 1}/{epochs}: loss {history[-1]}, {info['seconds']} s, peak {info['peak_ram_gb']} GB")
    return info


class LoraChat:
    """The tuned model behind the same chat() call as the other engines. The system prompt is not used: the model
    was trained with its own short instruction."""

    def __init__(self, base: str = BASE, adapter: Path = ADAPTER, threads: int = 6):
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer

        torch.set_num_threads(threads)
        self.tok = AutoTokenizer.from_pretrained(base)
        model = AutoModelForCausalLM.from_pretrained(base, dtype=torch.float32)
        self.model = PeftModel.from_pretrained(model, str(adapter)).merge_and_unload().eval()

    def chat(self, system: str, text: str, schema=None, max_tokens: int = 80) -> str:
        import torch

        ids = torch.tensor([prompt_ids(self.tok, text)])
        stop = [self.tok.eos_token_id, self.tok.convert_tokens_to_ids("<end_of_turn>")]
        with torch.no_grad():
            out = self.model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=min(max_tokens, 80),
                                      do_sample=False, eos_token_id=stop, pad_token_id=self.tok.pad_token_id)
        return self.tok.decode(out[0][ids.shape[1]:], skip_special_tokens=True).strip()
