"""Main approach (hybrid): code supplies the facts (date, place); a small local
vision-language model looks at the photos and writes only the activity phrase.

VLMs are good at "what's happening" but confidently invent dates and places, so splitting
the job keeps the facts exact and the description natural.
Model: Qwen3-VL-2B-Instruct (Apache-2.0). Override with the VLM_MODEL environment variable.
"""
from __future__ import annotations

import os
import re
from functools import lru_cache

import torch

from .baseline import compose
from .data import PhotoMeta, load_rgb
from .facts import page_facts

MODEL_ID = os.getenv("VLM_MODEL", "Qwen/Qwen3-VL-2B-Instruct")
MAX_SIDE = 448  # smaller images -> fewer image tokens -> much faster on CPU

# v2: examples deliberately avoid this dataset's four occasions. v1 used "Beach day",
# "Birthday party in the garden" etc. and the model copied them verbatim (a leak).
PROMPT_VERSION = "v2"
PROMPT = """These {n} photo(s) will share one page of a printed photobook.
Write a short, warm title phrase (2 to 5 words) for the occasion or activity shown, like
"Picnic by the lake", "First day of school", "Walking the dog", "Fun at the fair".
Rules: do NOT include any date, year, month or place name; no quotes; no emojis; one line only.
Hints from an image tagger (may be wrong): {labels}.
Title phrase:"""

GENERIC_LABELS = {"Person", "Human", "People", "Apparel", "Clothing", "Photo", "Photography", "Face", "Portrait"}
_DATES = re.compile(r"\b(19|20)\d{2}\b|\b(january|february|march|april|may|june|july|august|september|"
                    r"october|november|december)\b", re.I)


@lru_cache(maxsize=1)
def _load():
    from transformers import AutoModelForImageTextToText, AutoProcessor
    # float32: the M1 CPU has no native bfloat16 maths, so bf16 falls back to a very slow path
    model = AutoModelForImageTextToText.from_pretrained(MODEL_ID, dtype=torch.float32)
    return AutoProcessor.from_pretrained(MODEL_ID), model.eval()


def _top_labels(photos: list[PhotoMeta], k: int = 8) -> str:
    best: dict[str, float] = {}
    for p in photos:
        for name, conf in p.label_dict(60).items():
            if name not in GENERIC_LABELS:
                best[name] = max(best.get(name, 0), conf)
    return ", ".join(sorted(best, key=best.get, reverse=True)[:k]) or "none"


def clean_phrase(text: str, max_words: int = 6) -> str:
    """Guard-rail: first line only, strip quotes/prefixes, remove dates, cap length, sentence case."""
    text = text.strip().splitlines()[0] if text.strip() else ""
    text = re.sub(r"^(title( phrase)?:)\s*", "", text, flags=re.I).strip(" \"'*.#")
    text = _DATES.sub("", text)
    text = re.sub(r"\s+(in|at|on|,)\s*$", "", re.sub(r"\s{2,}", " ", text)).strip(" ,-")
    words = text.split()[:max_words]
    if not words:
        return ""
    if sum(w[:1].isupper() for w in words) > len(words) / 2:  # "Birthday Party" -> "Birthday party"
        words = [words[0]] + [w if w.isupper() else w.lower() for w in words[1:]]
    text = " ".join(words)
    return text[:1].upper() + text[1:]


@torch.no_grad()
def activity_phrase(photos: list[PhotoMeta], max_new_tokens: int = 16) -> tuple[str, str]:
    processor, model = _load()
    content = [{"type": "image", "image": load_rgb(p.path, MAX_SIDE)} for p in photos]
    content.append({"type": "text", "text": PROMPT.format(n=len(photos), labels=_top_labels(photos))})
    inputs = processor.apply_chat_template([{"role": "user", "content": content}], add_generation_prompt=True,
                                           tokenize=True, return_dict=True, return_tensors="pt")
    out = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)
    raw = processor.batch_decode(out[:, inputs["input_ids"].shape[1]:], skip_special_tokens=True)[0]
    return clean_phrase(raw), raw


def caption(photos: list[PhotoMeta]) -> tuple[str, dict]:
    phrase, raw = activity_phrase(photos)
    if not phrase:  # model failure -> fall back to the baseline
        from . import baseline
        cap, info = baseline.caption(photos)
        return cap, {**info, "raw": raw, "fallback": True}
    return compose(phrase, *page_facts(photos)), {"event": phrase, "raw": raw, "prompt_version": PROMPT_VERSION}
