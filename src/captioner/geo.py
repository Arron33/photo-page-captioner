"""Offline reverse geocoding (GeoNames towns, bundled with the package): no location leaves
the machine. Trade-off: town-level only, no landmarks or venues."""
from __future__ import annotations

from functools import lru_cache

import reverse_geocode


@lru_cache(maxsize=4096)
def _lookup(lat: float, lon: float) -> tuple[str | None, str | None]:
    r = reverse_geocode.search([(lat, lon)])[0]
    return r.get("city"), r.get("country")


def place_of(lat: float, lon: float) -> tuple[str | None, str | None]:
    """(town, country) for a GPS point."""
    return _lookup(round(lat, 3), round(lon, 3))
