"""Caption one page from the command line:
  python scripts/caption.py /data/skiing-holiday/Image_1.jpg /data/skiing-holiday/Image_10.jpg --method vlm --json
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from captioner.pipeline import METHODS, generate_caption_detailed

ap = argparse.ArgumentParser()
ap.add_argument("images", nargs="+")
ap.add_argument("--method", choices=METHODS, default="vlm")
ap.add_argument("--json", action="store_true")
a = ap.parse_args()
r = generate_caption_detailed(a.images, a.method)
print(json.dumps(r, indent=1) if a.json else r["caption"])
