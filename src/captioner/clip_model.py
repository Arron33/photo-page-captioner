"""CLIP, used only for evaluation (CLIPScore). It is a different model from the captioner,
so it acts as an independent judge of image-text fit. open_clip ViT-B-32, LAION-2B weights."""
from __future__ import annotations

from functools import lru_cache

import torch

from .data import load_rgb


@lru_cache(maxsize=1)
def _load():
    import open_clip
    model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="laion2b_s34b_b79k")
    return model.eval(), preprocess, open_clip.get_tokenizer("ViT-B-32")


@torch.no_grad()
def embed_images(paths: list[str]) -> torch.Tensor:
    model, preprocess, _ = _load()
    return torch.nn.functional.normalize(model.encode_image(torch.stack([preprocess(load_rgb(p)) for p in paths])), dim=-1)


@torch.no_grad()
def embed_texts(texts: list[str]) -> torch.Tensor:
    model, _, tokenize = _load()
    return torch.nn.functional.normalize(model.encode_text(tokenize(texts)), dim=-1)
