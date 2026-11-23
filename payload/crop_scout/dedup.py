"""Merge detections of the same plant seen in several frames (FR-4)."""
from __future__ import annotations

from dataclasses import dataclass, field

from .geotag import distance_m


@dataclass
class GeoDetection:
    lat: float
    lon: float
    cls: str
    conf: float
    frame: str  # file name of the saved frame
    t: float  # unix time


@dataclass
class Plant:
    lat: float
    lon: float
    cls: str
    conf: float
    best_frame: str
    hits: int = 1
    _lat_sum: float = field(default=0.0, repr=False)
    _lon_sum: float = field(default=0.0, repr=False)


class Deduplicator:
    """Greedy clustering: a detection joins the nearest plant of the same class within radius_m."""

    def __init__(self, radius_m: float = 0.75):
        self.radius_m = radius_m
        self.plants: list[Plant] = []

    def add(self, det: GeoDetection) -> Plant:
        best, best_d = None, self.radius_m
        for p in self.plants:
            if p.cls != det.cls:
                continue
            d = distance_m(p.lat, p.lon, det.lat, det.lon)
            if d <= best_d:
                best, best_d = p, d
        if best is None:
            p = Plant(det.lat, det.lon, det.cls, det.conf, det.frame, 1, det.lat, det.lon)
            self.plants.append(p)
            return p
        best.hits += 1
        best._lat_sum += det.lat
        best._lon_sum += det.lon
        best.lat = best._lat_sum / best.hits
        best.lon = best._lon_sum / best.hits
        if det.conf > best.conf:
            best.conf, best.best_frame = det.conf, det.frame
        return best

    def confirmed(self, min_hits: int = 2) -> list[Plant]:
        return [p for p in self.plants if p.hits >= min_hits]
