"""Exploratory data analysis: what's in the dataset and which features are useful.
Writes <out>/report.md and two plots.
  python scripts/eda.py --data /data --out outputs/eda
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from captioner.data import list_albums, load_photo
from captioner.geo import place_of

# Labels that would identify each album's occasion, to test how often Rekognition finds it
EVENT_WORDS = {"day-at-beach": ["Beach", "Sea", "Ocean", "Sand", "Coast"],
               "garden-birthday-party": ["Birthday Party", "Party", "Birthday Cake", "Cake", "Balloon", "Garden"],
               "skiing-holiday": ["Skiing", "Ski", "Snow", "Mountain", "Winter"],
               "summer-with-grandkids": ["Child", "Kid", "Family", "Grass", "Park"]}

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data")
ap.add_argument("--out", default="outputs/eda")
a = ap.parse_args()
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)

rows, label_rows = [], []
for album, files in list_albums(a.data).items():
    for f in files:
        p = load_photo(f)
        n_people = max((l.n_instances for l in p.labels if l.name == "Person"), default=0)
        rows.append(dict(album=album, file=f.name, ts=p.timestamp, lat=p.lat, lon=p.lon,
                         n_labels=len(p.labels), n_people=n_people))
        label_rows += [dict(album=album, file=f.name, label=l.name, conf=l.confidence) for l in p.labels]
df, lab = pd.DataFrame(rows), pd.DataFrame(label_rows)
album_size = df.groupby("album").size()

md = ["# EDA report", "",
      f"- Photos: {len(df)} across {df.album.nunique()} albums",
      f"- Photos with timestamp: {df.ts.notna().sum()}, with GPS: {df.lat.notna().sum()}",
      f"- Distinct Rekognition labels: {lab.label.nunique()}; labels per photo: "
      f"median {df.n_labels.median():.0f}, min {df.n_labels.min()}, max {df.n_labels.max()}",
      f"- Label confidence: median {lab.conf.median():.1f}, {100 * (lab.conf < 70).mean():.0f}% below 70", "",
      "## Per album", "", "| album | photos | first | last | distinct days | GPS points | place | median people |",
      "|---|---|---|---|---|---|---|---|"]
for album, g in df.groupby("album"):
    n_points = len(g[["lat", "lon"]].round(3).drop_duplicates())
    place = ", ".join(x for x in place_of(g.lat.median(), g.lon.median()) if x)
    md.append(f"| {album} | {len(g)} | {g.ts.min()} | {g.ts.max()} | {g.ts.dt.date.nunique()} | "
              f"{n_points} | {place} | {g.n_people.median():.0f} |")

# Distinctive labels: share of the album's photos with the label x inverse album frequency (TF-IDF-like)
freq = lab.groupby(["album", "label"]).file.nunique().rename("n").reset_index()
freq["frac"] = freq.n / freq.album.map(album_size)
albums_with = freq.groupby("label").album.nunique()
freq["score"] = freq.frac * freq.label.map(lambda l: math.log(df.album.nunique() / albums_with[l]) + 1e-3)
md += ["", "## Most common and most distinctive labels per album", ""]
for album, g in freq.groupby("album"):
    fmt = lambda t: ", ".join(f"{r.label} ({r.frac:.0%})" for r in t.itertuples())
    md += [f"**{album}**", f"- common: {fmt(g.nlargest(10, 'frac'))}", f"- distinctive: {fmt(g.nlargest(10, 'score'))}", ""]

md += ["## Coverage of event-defining labels (share of photos with any of them)", ""]
for album, words in EVENT_WORDS.items():
    n = lab[(lab.album == album) & lab.label.isin(words)].file.nunique()
    md.append(f"- {album}: {n}/{album_size[album]} ({n / album_size[album]:.0%}) have any of {words}")

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
lab.conf.plot.hist(bins=30, ax=axes[0], title="Rekognition label confidence")
df.groupby("album").n_labels.plot.hist(bins=20, alpha=0.5, ax=axes[1], legend=True, title="Labels per photo")
fig.tight_layout()
fig.savefig(out / "labels.png", dpi=110)
fig, ax = plt.subplots(figsize=(9, 3.5))
for album, g in df.groupby("album"):
    ax.scatter(g.ts, [album] * len(g), s=10)
ax.set_title("Photo timestamps by album")
fig.tight_layout()
fig.savefig(out / "timestamps.png", dpi=110)
md += ["", "![labels](labels.png)", "", "![timestamps](timestamps.png)", ""]
(out / "report.md").write_text("\n".join(md))
print("\n".join(md))
