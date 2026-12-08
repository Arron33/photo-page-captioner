"""Blind human rating of the two methods.
  python scripts/human_eval.py sheet --in-dir outputs/test  -> human/sheet.html + human/ratings.csv to fill in
  python scripts/human_eval.py score --in-dir outputs/test  -> human/results.md
Captions appear as A/B in random order per page, so the rater can't tell which method wrote
which. Rubric, 1-5 each: accuracy (is everything true?), specificity (distinctive, not
generic?), keep (would you keep this title in your printed book?).
"""
import argparse
import base64
import io
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd

from captioner.data import load_rgb

METHODS = ["baseline", "vlm"]
SCORES = ["accuracy", "specificity", "keep"]


def thumb(path: str) -> str:
    buf = io.BytesIO()
    load_rgb(path, 260).save(buf, "JPEG", quality=70)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def sheet(in_dir: Path, out: Path, n_pages: int, seed: int) -> None:
    caps = {m: {(r := json.loads(l))["id"]: r for l in (in_dir / f"captions_{m}.jsonl").read_text().splitlines()}
            for m in METHODS}
    rng = random.Random(seed)
    ids = sorted(rng.sample(sorted(set(caps["baseline"]) & set(caps["vlm"])), n_pages))
    rows, key, html = [], [], ["<html><body style='font-family:sans-serif'><h1>Caption rating sheet</h1>"]
    for pid in ids:
        order = METHODS[:]
        rng.shuffle(order)
        html.append(f"<h3>{pid}</h3>" + "".join(f"<img src='{thumb(p)}' style='margin:4px'>"
                                               for p in caps[order[0]][pid]["images"]) + "<ol type='A'>")
        for letter, m in zip("AB", order):
            html.append(f"<li>{caps[m][pid]['caption']}</li>")
            rows.append({"page": pid, "option": letter, "caption": caps[m][pid]["caption"]} | dict.fromkeys(SCORES, ""))
            key.append({"page": pid, "option": letter, "method": m})
        html.append("</ol><hr>")
    out.mkdir(parents=True, exist_ok=True)
    (out / "sheet.html").write_text("\n".join(html))
    pd.DataFrame(rows).to_csv(out / "ratings.csv", index=False)
    pd.DataFrame(key).to_csv(out / ".key.csv", index=False)
    print(f"wrote {out / 'sheet.html'} and {out / 'ratings.csv'} ({len(ids)} pages)")


def score(out: Path) -> None:
    r = pd.read_csv(out / "ratings.csv").merge(pd.read_csv(out / ".key.csv"), on=["page", "option"]).dropna(subset=SCORES)
    wins = r.loc[r.groupby("page").keep.idxmax()].method.value_counts()
    md = ["# Human ratings", "", r.groupby("method")[SCORES].agg(["mean", "std", "count"]).round(2).to_markdown(), "",
          "## Pages where each method had the best 'keep' score", "", wins.to_markdown(), ""]
    (out / "results.md").write_text("\n".join(md))
    print("\n".join(md))


ap = argparse.ArgumentParser()
ap.add_argument("cmd", choices=["sheet", "score"])
ap.add_argument("--in-dir", default="outputs")
ap.add_argument("--pages", type=int, default=20)
ap.add_argument("--seed", type=int, default=1)
a = ap.parse_args()
if a.cmd == "sheet":
    sheet(Path(a.in_dir), Path(a.in_dir) / "human", a.pages, a.seed)
else:
    score(Path(a.in_dir) / "human")
