"""Public entry point: generate_caption(image_paths) -> str.

load metadata (EXIF + Rekognition) -> facts in code (date, place)
-> activity phrase (baseline rules | local VLM) -> template.
"""
from __future__ import annotations

import importlib
import time

from .data import load_photo

METHODS = ("baseline", "vlm")


def generate_caption_detailed(image_paths: list[str], method: str = "vlm") -> dict:
    if not 1 <= len(image_paths) <= 3:
        raise ValueError("a page holds 1-3 images")
    if method not in METHODS:
        raise ValueError(f"unknown method {method!r}, choose from {METHODS}")
    t0 = time.perf_counter()
    photos = [load_photo(p) for p in image_paths]
    caption, info = importlib.import_module(f"captioner.{method}").caption(photos)
    return {"caption": caption, "method": method, "latency_s": round(time.perf_counter() - t0, 3), **info}


def generate_caption(image_paths: list[str], method: str = "vlm") -> str:
    """Caption a page of 1-3 photos with 'vlm' (default) or 'baseline'."""
    return generate_caption_detailed(image_paths, method)["caption"]
