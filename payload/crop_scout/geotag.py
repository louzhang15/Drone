"""Project image pixels to ground latitude and longitude.

Assumes a fixed nadir camera: image top points to the drone's nose,
image right points to the drone's right side, optical axis points down.
Ground is treated as flat at the takeoff altitude (relative altitude from PX4).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

EARTH_RADIUS_M = 6_378_137.0


@dataclass
class Intrinsics:
    fx: float
    fy: float
    cx: float
    cy: float

    @classmethod
    def from_fov(cls, width: int, height: int, hfov_deg: float) -> "Intrinsics":
        fx = (width / 2) / math.tan(math.radians(hfov_deg) / 2)
        return cls(fx=fx, fy=fx, cx=width / 2, cy=height / 2)


@dataclass
class Pose:
    lat: float  # degrees
    lon: float  # degrees
    alt_m: float  # metres above ground (relative altitude)
    roll: float = 0.0  # radians
    pitch: float = 0.0  # radians
    yaw: float = 0.0  # radians, 0 = north, clockwise positive


def _body_to_ned(v, roll, pitch, yaw):
    """Rotate a body-frame vector (x fwd, y right, z down) into NED (ZYX Euler)."""
    x, y, z = v
    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    n = cy * cp * x + (cy * sp * sr - sy * cr) * y + (cy * sp * cr + sy * sr) * z
    e = sy * cp * x + (sy * sp * sr + cy * cr) * y + (sy * sp * cr - cy * sr) * z
    d = -sp * x + cp * sr * y + cp * cr * z
    return n, e, d


def pixel_to_latlon(u: float, v: float, pose: Pose, k: Intrinsics) -> tuple[float, float] | None:
    """Return (lat, lon) of the ground point seen at pixel (u, v), or None if the ray misses the ground."""
    xi = (u - k.cx) / k.fx  # image right
    yi = (v - k.cy) / k.fy  # image down
    body = (-yi, xi, 1.0)  # image down = body backward, image right = body right, axis = body down
    n, e, d = _body_to_ned(body, pose.roll, pose.pitch, pose.yaw)
    if d <= 1e-6 or pose.alt_m <= 0:
        return None
    t = pose.alt_m / d
    north, east = n * t, e * t
    lat = pose.lat + math.degrees(north / EARTH_RADIUS_M)
    lon = pose.lon + math.degrees(east / (EARTH_RADIUS_M * math.cos(math.radians(pose.lat))))
    return lat, lon


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Haversine distance in metres."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))
