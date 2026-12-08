"""Page-level facts that code, not a model, is responsible for: when and where.

Deterministic, so a caption can never hallucinate a date or place, and cheap enough for a phone.
"""
from __future__ import annotations

import math
from collections import Counter
from datetime import datetime

from .data import PhotoMeta
from .geo import place_of

SEASONS = {12: "Winter", 1: "Winter", 2: "Winter", 3: "Spring", 4: "Spring", 5: "Spring",
           6: "Summer", 7: "Summer", 8: "Summer", 9: "Autumn", 10: "Autumn", 11: "Autumn"}


def _ordinal(n: int) -> str:
    return f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def date_phrase(timestamps: list[datetime | None]) -> str | None:
    """Most specific phrase that is true for every photo on the page."""
    ts = sorted(t for t in timestamps if t)
    if not ts:
        return None
    a, b = ts[0], ts[-1]
    if a.date() == b.date():
        return f"{_ordinal(a.day)} {a:%B %Y}"
    if (b - a).days <= 6:  # a short trip or weekend
        return f"{a.day}-{b.day} {a:%B %Y}" if a.month == b.month else f"{a:%B} - {b:%B %Y}"
    if (a.year, a.month) == (b.year, b.month):
        return f"{a:%B %Y}"
    if (b - a).days <= 92 and SEASONS[a.month] == SEASONS[b.month]:
        return f"{SEASONS[a.month]} {b.year if a.month == 12 else a.year}"
    return str(a.year) if a.year == b.year else f"{a.year}-{b.year}"


def _km(a: tuple[float, float], b: tuple[float, float]) -> float:
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def place_phrase(photos: list[PhotoMeta], max_spread_km: float = 30) -> str | None:
    """Town if all photos are close together, else the shared country, else nothing."""
    pts = [(p.lat, p.lon) for p in photos if p.lat is not None]
    if not pts:
        return None
    places = [place_of(*pt) for pt in pts]
    if max(_km(x, y) for x in pts for y in pts) <= max_spread_km:
        town, country = Counter(places).most_common(1)[0][0]
        return town or country
    countries = {country for _, country in places}
    return places[0][1] if len(countries) == 1 else None


def page_facts(photos: list[PhotoMeta]) -> tuple[str | None, str | None]:
    """(place, date) phrases for a page."""
    return place_phrase(photos), date_phrase([p.timestamp for p in photos])
