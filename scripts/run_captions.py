"""Caption every evaluation page with each method -> <out-dir>/captions_<method>.jsonl.
Resumable: pages already in the file are skipped.
  python scripts/run_captions.py --pages outputs/pages.json --out-dir outputs --methods baseline vlm
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from captioner.pipeline import generate_caption_detailed

ap = argparse.ArgumentParser()
ap.add_argument("--pages", default="outputs/pages.json")
ap.add_argument("--out-dir", default="outputs")
ap.add_argument("--methods", nargs="+", default=["baseline", "vlm"])
a = ap.parse_args()
pages = json.loads(Path(a.pages).read_text())
for method in a.methods:
    path = Path(a.out_dir) / f"captions_{method}.jsonl"
    done = {json.loads(l)["id"] for l in path.read_text().splitlines()} if path.exists() else set()
    with path.open("a") as f:
        for i, page in enumerate(pages):
            if page["id"] in done:
                continue
            r = {k: page[k] for k in ("id", "album", "kind", "images")} | generate_caption_detailed(page["images"], method)
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(f"[{method} {i + 1}/{len(pages)}] {r['latency_s']:.1f}s  {page['id']}: {r['caption']}")
