"""Baseline: Rekognition labels -> event via a hand-written keyword map -> template.

No training, fully explainable, and every word traces to a label or to metadata.
It sets the bar the VLM has to beat. Caveat: the map was written after seeing the data.
"""
from __future__ import annotations

import re

from .data import PhotoMeta
from .facts import page_facts

# event phrase -> {Rekognition label: weight}
EVENTS: dict[str, dict[str, float]] = {
    "Beach day": {"Beach": 3, "Sea": 2, "Ocean": 2, "Coast": 2, "Shoreline": 2, "Sand": 2, "Swimwear": 2,
                  "Surfing": 3, "Bikini": 2, "Water": 0.5},
    "Birthday party": {"Birthday Party": 4, "Birthday Cake": 4, "Party Hat": 3, "Party": 2, "Balloon": 2,
                       "Cake": 1.5, "Candle": 1},
    "Skiing trip": {"Skiing": 4, "Ski": 3, "Piste": 3, "Snowboarding": 3, "Snow": 1.5, "Helmet": 0.5,
                    "Mountain": 1, "Winter": 1},
    "Baking at home": {"Cooktop": 2, "Baking": 3, "Biscuit": 2, "Cookie": 2, "Bread": 1, "Kitchen": 2, "Oven": 2},
    "Picnic": {"Picnic": 3, "Lawn": 1, "Grass": 0.5},
    "Garden fun": {"Garden": 2, "Backyard": 2, "Yard": 1.5, "Lawn": 1, "Plant": 0.5, "Flower": 0.5},
    "Day out in nature": {"Nature": 0.5, "Outdoors": 0.5, "Mountain": 0.5, "Park": 1, "Hiking": 2},
    "Family time": {"Family": 1.5, "Child": 0.7, "Kid": 0.7, "People": 0.3},
}
FALLBACK = "Memories"


def pick_event(photos: list[PhotoMeta], min_conf: float = 55, min_score: float = 0.5) -> str:
    """Highest-scoring event: sum of weight * confidence over matching labels, averaged over photos."""
    labels = [p.label_dict(min_conf) for p in photos]
    scores = {e: sum(w * l[k] / 100 for l in labels for k, w in kw.items() if k in l) / len(photos)
              for e, kw in EVENTS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] >= min_score else FALLBACK


def compose(event: str, place: str | None, date: str | None) -> str:
    """'{event} {at|in} {place}, {date}', with small fixes so it reads naturally."""
    text = event
    if place:
        last = place.split()[-1]
        # "Family on the beach at Bondi Beach" repeats itself -> "... at Bondi"
        if len(place.split()) > 1 and last in {"Beach", "Bay"} and last.lower() in event.lower():
            place = place.rsplit(" ", 1)[0]
        if re.search(r"\b(in|at|on) the \w+$", event):  # "Party in the garden, Brockley"
            text += f", {place}"
        else:  # "Beach day at Bondi", "Skiing trip in Yuzawa"
            text += f" {'at' if last in {'Beach', 'Bay', 'Park'} else 'in'} {place}"
    if date:
        text += f", {date}"
    return text


def caption(photos: list[PhotoMeta]) -> tuple[str, dict]:
    event = pick_event(photos)
    return compose(event, *page_facts(photos)), {"event": event}
