"""Build seeded evaluation sets of photobook pages (1-3 photos each).

  dev  (outputs/pages.json): used while building rules and prompts; photos may repeat.
  test (outputs/test/pages.json, --holdout): ONLY photos that never appear on a dev page,
       each used at most once, so test pages are unseen and more independent.
'mixed' pages take photos from two albums: a stress test where the right title is generic.
  python scripts/make_pages.py --data /data
  python scripts/make_pages.py --data /data --holdout outputs/pages.json --out outputs/test/pages.json --per-album 10 --mixed 4 --seed 2025
"""
import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from captioner.data import list_albums

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data")
ap.add_argument("--out", default="outputs/pages.json")
ap.add_argument("--per-album", type=int, default=15)
ap.add_argument("--mixed", type=int, default=8)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--holdout", help="dev pages.json whose photos must be excluded")
a = ap.parse_args()
rng = random.Random(a.seed)
albums = {k: [str(p) for p in v] for k, v in list_albums(a.data).items()}
prefix = ""
if a.holdout:
    seen = {img for pg in json.loads(Path(a.holdout).read_text()) for img in pg["images"]}
    albums = {k: [f for f in v if f not in seen] for k, v in albums.items()}
    prefix = "test-"
    for k, v in albums.items():
        rng.shuffle(v)
        print(f"{k}: {len(v)} unseen photos available")


def take(album: str, n: int) -> list[str]:
    if not a.holdout:  # dev: sample with reuse across pages
        return rng.sample(albums[album], n)
    picked, albums[album] = albums[album][:n], albums[album][n:]  # test: each photo used once
    if len(picked) < n:
        raise SystemExit(f"not enough unseen photos in {album}")
    return picked


pages = [{"id": f"{prefix}{album}-{i:02d}", "album": album, "kind": "album",
          "images": take(album, rng.choice([1, 2, 2, 3, 3]))}
         for album in list(albums) for i in range(a.per_album)]
for i in range(a.mixed):
    x, y = rng.sample(list(albums), 2)
    pages.append({"id": f"{prefix}mixed-{i:02d}", "album": f"{x}+{y}", "kind": "mixed",
                  "images": take(x, 1) + take(y, 1)})
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
Path(a.out).write_text(json.dumps(pages, indent=1))
print(f"wrote {len(pages)} pages to {a.out}")
