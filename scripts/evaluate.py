"""Reference-free evaluation. There is no ground truth, so several checks each catch a
different failure (see WRITEUP.md section 4):
 1. Event accuracy: album folder names as weak labels for the occasion (keyword match).
 2. Fact leaks: dates or places inside the activity phrase, and in the raw VLM output.
 3. CLIPScore: image-text fit judged by CLIP, a different model from the captioner.
 4. Discrimination: does a page's phrase fit its own photos better than other albums' phrases?
 5. Specificity and consistency: generic-title rate; distinct phrases and entropy per album.
 6. Form and cost: length and latency.
Uncertainty: two-stage bootstrap clustered by album, because pages from one album share an
event, place and date and are not independent.
  python scripts/evaluate.py --in-dir outputs/test --out outputs/test/eval
"""
import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np
import pandas as pd

ALBUM_KEYWORDS = {
    "day-at-beach": ["beach", "sea", "seaside", "sand", "surf", "coast", "shore", "swim", "ocean"],
    "garden-birthday-party": ["birthday", "party", "celebrat", "cake"],
    "skiing-holiday": ["ski", "snow", "slope", "piste", "mountain", "winter"],
    "summer-with-grandkids": ["bak", "cook", "biscuit", "cookie", "kitchen", "grand", "garden", "play", "summer",
                              "kid", "child", "face paint"],
}
GENERIC = {"memories", "family time", "family photos", "good times", "fun times", "moments"}
FACTS = re.compile(r"\b(19|20)\d\d\b|\b(january|february|march|april|may|june|july|august|september|october|"
                   r"november|december)\b|\b(australia|japan|united kingdom|england|london|sydney|tokyo|bondi|"
                   r"brockley|yuzawa|knutsford|cheshire)\b", re.I)


def event_correct(album: str, event: str) -> float | None:
    """1.0 if the phrase mentions the album's occasion, None for mixed pages."""
    if album not in ALBUM_KEYWORDS:
        return None
    return float(any(k in event.lower() for k in ALBUM_KEYWORDS[album]))


def cluster_bootstrap(df: pd.DataFrame, col: str, n_boot: int = 2000, seed: int = 0) -> tuple[float, float, float]:
    """Mean and 95% CI from resampling albums, then pages within each album."""
    rng = np.random.default_rng(seed)
    groups = [g for g in (g[col].dropna().to_numpy(dtype=float) for _, g in df.groupby("album")) if len(g)]
    stats = [np.concatenate([rng.choice(groups[i], len(groups[i])) for i in rng.integers(0, len(groups), len(groups))]).mean()
             for _ in range(n_boot)]
    return float(np.concatenate(groups).mean()), *np.percentile(stats, [2.5, 97.5])


def bootstrap_table(ga: pd.DataFrame) -> str:
    cols = [c for c in ["event_correct", "generic", "clip_score_event"] if c in ga]
    rows = [(m, c, *cluster_bootstrap(g, c)) for m, g in ga.groupby("method", sort=False) for c in cols]
    if {"vlm", "baseline"} <= set(ga.method):  # paired difference on the same pages
        for c in cols:
            w = ga.pivot_table(index=["album", "id"], columns="method", values=c, aggfunc="first").dropna()
            rows.append(("vlm - baseline", c, *cluster_bootstrap((w.vlm - w.baseline).rename("d").reset_index(), "d")))
    return pd.DataFrame([{"method": m, "metric": c, "mean": round(mean, 3), "95% CI": f"[{lo:.2f}, {hi:.2f}]"}
                         for m, c, mean, lo, hi in rows]).to_markdown(index=False)


def add_clip_metrics(df: pd.DataFrame) -> None:
    import torch
    from captioner.clip_model import embed_images, embed_texts
    cache = {}

    def page_emb(images):  # mean of the page's image embeddings, renormalised
        if tuple(images) not in cache:
            e = embed_images(list(images)).mean(0)
            cache[tuple(images)] = e / e.norm()
        return cache[tuple(images)]

    score = lambda imgs, text: 2.5 * max(float(page_emb(imgs) @ embed_texts([text])[0]), 0)  # CLIPScore
    df["clip_score_full"] = [score(i, c) for i, c in zip(df.images, df.caption)]
    df["clip_score_event"] = [score(i, e) for i, e in zip(df.images, df.event)]
    disc = {}
    for _, g in df[df.kind == "album"].groupby("method"):
        sims = torch.stack([page_emb(i) for i in g.images]) @ embed_texts(g.event.tolist()).T
        albums = g.album.tolist()
        for r, idx in enumerate(g.index):
            other = [c for c, al in enumerate(albums) if al != albums[r]]
            disc[idx] = float((sims[r, other] < sims[r, r]).float().mean())
    df["discrimination"] = pd.Series(disc)


def entropy(s: pd.Series) -> float:
    return -sum(c / len(s) * math.log2(c / len(s)) for c in Counter(s).values())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in-dir", default="outputs")
    ap.add_argument("--out", default="outputs/eval")
    ap.add_argument("--no-clip", action="store_true")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    df = pd.concat([pd.read_json(p, lines=True) for m in ("baseline", "vlm")
                    if (p := Path(a.in_dir) / f"captions_{m}.jsonl").exists()], ignore_index=True)
    if "raw" not in df:
        df["raw"] = None
    df["event_correct"] = [event_correct(al, ev) for al, ev in zip(df.album, df.event)]
    df["generic"] = df.event.str.lower().isin(GENERIC).astype(float)
    df["event_leak"] = df.event.map(lambda t: bool(FACTS.search(t)))
    df["raw_leak"] = df.raw.map(lambda t: bool(FACTS.search(t)) if isinstance(t, str) else None)
    if not a.no_clip:
        add_clip_metrics(df)
    df.to_csv(out / "per_page.csv", index=False)

    rows = []
    for m, g in df.groupby("method", sort=False):
        ga = g[g.kind == "album"]
        r = {"method": m, "event_acc": ga.event_correct.mean(), "generic_rate": g.generic.mean(),
             "fact_leak_in_phrase": g.event_leak.mean(), "raw_model_leak": g.raw_leak.dropna().astype(float).mean(),
             "unique_events_per_album": ga.groupby("album").event.nunique().mean(),
             "event_entropy_bits": ga.groupby("album").event.apply(entropy).mean(),
             "mean_words": g.caption.str.split().map(len).mean(), "max_chars": g.caption.str.len().max(),
             "latency_mean_s": g.latency_s.mean(), "latency_p95_s": g.latency_s.quantile(0.95)}
        if "clip_score_full" in g:
            r |= {"clipscore_full": g.clip_score_full.mean(), "clipscore_event": g.clip_score_event.mean(),
                  "discrimination": ga.discrimination.mean()}
        rows.append(r)

    album_pages = df[df.kind == "album"]
    examples = df.sort_values("id").groupby(["method", "album"]).head(3)
    fails = df[df.event_correct == 0][["method", "id", "caption"]]
    md = ["# Evaluation summary", "", pd.DataFrame(rows).set_index("method").round(3).to_markdown(), "",
          "## Uncertainty (two-stage bootstrap clustered by album)", "", bootstrap_table(album_pages), "",
          "## Event accuracy by album", "",
          album_pages.pivot_table(index="album", columns="method", values="event_correct").round(2).to_markdown(), "",
          "## Example captions (first 3 pages per album + mixed)", "",
          examples.pivot_table(index="id", columns="method", values="caption", aggfunc="first").to_markdown(), "",
          "## Failure cases (event judged wrong)", "", fails.to_markdown(index=False) if len(fails) else "none", ""]
    (out / "summary.md").write_text("\n".join(md))
    print("\n".join(md[:8]))


if __name__ == "__main__":
    main()
