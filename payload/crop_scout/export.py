"""Write the post-flight map as GeoJSON (FR-5)."""
from __future__ import annotations

import json
from pathlib import Path

from .dedup import Plant


def to_geojson(plants: list[Plant]) -> dict:
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(p.lon, 7), round(p.lat, 7)]},
                "properties": {
                    "class": p.cls,
                    "confidence": round(p.conf, 3),
                    "hits": p.hits,
                    "image": p.best_frame,
                },
            }
            for p in plants
        ],
    }


def write_geojson(plants: list[Plant], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(to_geojson(plants), indent=2))
    return path
