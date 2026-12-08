"""Leave-one-album-out test for the baseline's rules.

The keyword map was written after seeing all four albums, so its score is optimistic.
Deleting the rule(s) that exist only because of album X simulates having never seen X.
The VLM has no per-album rules, so it needs no such adjustment.
  python scripts/loao_baseline.py --pages outputs/test/pages.json --out outputs/test/eval/loao_baseline.md
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pandas as pd

from captioner import baseline
from captioner.data import load_photo
from evaluate import event_correct

ALBUM_RULES = {"day-at-beach": ["Beach day"], "garden-birthday-party": ["Birthday party"],
               "skiing-holiday": ["Skiing trip"], "summer-with-grandkids": ["Baking at home", "Garden fun"]}

ap = argparse.ArgumentParser()
ap.add_argument("--pages", default="outputs/pages.json")
ap.add_argument("--out", default="outputs/eval/loao_baseline.md")
a = ap.parse_args()
pages = [p for p in json.loads(Path(a.pages).read_text()) if p["kind"] == "album"]
all_rules, rows = dict(baseline.EVENTS), []
for album, drop in ALBUM_RULES.items():
    photos = [[load_photo(i) for i in p["images"]] for p in pages if p["album"] == album]
    for setting, rules in [("all rules", all_rules), ("rules without this album", {k: v for k, v in all_rules.items() if k not in drop})]:
        baseline.EVENTS = rules
        acc = [event_correct(album, baseline.pick_event(ph)) for ph in photos]
        rows.append({"album": album, "setting": setting, "event_acc": sum(acc) / len(acc)})
baseline.EVENTS = all_rules
md = "# Baseline leave-one-album-out\n\n" + pd.DataFrame(rows).pivot(index="album", columns="setting", values="event_acc").round(2).to_markdown() + "\n"
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
Path(a.out).write_text(md)
print(md)
