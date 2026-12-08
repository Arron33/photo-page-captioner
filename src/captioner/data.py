"""Photo loading: EXIF (timestamp, GPS), Rekognition labels and correctly rotated pixels.

The Rekognition files are AWS-CLI output, not strict JSON (keys are unquoted), so we
quote the keys with a regex before parsing.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageOps

_UNQUOTED_KEY = re.compile(r'([{,]\s*)([A-Za-z_][A-Za-z0-9_]*)\s*:')


@dataclass
class Label:
    name: str
    confidence: float  # 0-100
    n_instances: int


@dataclass
class PhotoMeta:
    path: str
    timestamp: datetime | None
    lat: float | None
    lon: float | None
    labels: list[Label]

    def label_dict(self, min_conf: float = 0.0) -> dict[str, float]:
        return {l.name: l.confidence for l in self.labels if l.confidence >= min_conf}


def parse_rekognition(text: str) -> list[Label]:
    data = json.loads(_UNQUOTED_KEY.sub(r'\1"\2":', text))
    return [Label(l["Name"], float(l["Confidence"]), len(l.get("Instances", []))) for l in data.get("Labels", [])]


def _deg(dms, ref) -> float:
    deg = float(dms[0]) + float(dms[1]) / 60 + float(dms[2]) / 3600
    return -deg if ref in ("S", "W") else deg


def load_photo(path: str | Path) -> PhotoMeta:
    path = Path(path)
    with Image.open(path) as im:
        exif = im.getexif()
    raw_ts = exif.get_ifd(0x8769).get(0x9003) or exif.get(0x0132)  # DateTimeOriginal, else DateTime
    gps = exif.get_ifd(0x8825)
    try:
        ts = datetime.strptime(str(raw_ts).strip("\x00 "), "%Y:%m:%d %H:%M:%S") if raw_ts else None
    except ValueError:
        ts = None
    try:
        lat, lon = _deg(gps[2], gps.get(1, "N")), _deg(gps[4], gps.get(3, "E"))
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        lat = lon = None
    sidecar = path.with_name(path.name + ".json")
    labels = parse_rekognition(sidecar.read_text()) if sidecar.exists() else []
    return PhotoMeta(str(path), ts, lat, lon, labels)


def load_rgb(path: str, max_side: int | None = None) -> Image.Image:
    """Load pixels the right way up (EDA found photos stored rotated via EXIF orientation)."""
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
    if max_side:
        im.thumbnail((max_side, max_side))
    return im


def list_albums(data_dir: str | Path) -> dict[str, list[Path]]:
    return {d.name: sorted(d.glob("*.jpg")) for d in sorted(Path(data_dir).iterdir()) if d.is_dir()}
