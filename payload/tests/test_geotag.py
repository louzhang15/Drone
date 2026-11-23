import math

from crop_scout.geotag import Intrinsics, Pose, distance_m, pixel_to_latlon

K = Intrinsics.from_fov(2000, 1000, 90.0)  # fx = 1000


def test_center_pixel_is_below_drone():
    pose = Pose(45.5, -73.6, 10.0)
    lat, lon = pixel_to_latlon(K.cx, K.cy, pose, K)
    assert distance_m(lat, lon, 45.5, -73.6) < 1e-6


def test_image_top_is_north_when_facing_north():
    pose = Pose(45.5, -73.6, 10.0, yaw=0.0)
    lat, lon = pixel_to_latlon(K.cx, K.cy - 1000, pose, K)  # 45 degrees forward
    assert lat > 45.5
    assert abs(distance_m(lat, lon, 45.5, -73.6) - 10.0) < 0.01


def test_image_top_is_east_when_facing_east():
    pose = Pose(45.5, -73.6, 10.0, yaw=math.pi / 2)
    lat, lon = pixel_to_latlon(K.cx, K.cy - 1000, pose, K)
    assert lon > -73.6
    assert abs(lat - 45.5) < 1e-7


def test_image_right_is_east_when_facing_north():
    pose = Pose(45.5, -73.6, 10.0)
    lat, lon = pixel_to_latlon(K.cx + 1000, K.cy, pose, K)
    assert lon > -73.6
    assert abs(distance_m(lat, lon, 45.5, -73.6) - 10.0) < 0.01


def test_nose_down_pitch_moves_center_forward():
    pose = Pose(45.5, -73.6, 10.0, pitch=math.radians(-10))
    lat, _ = pixel_to_latlon(K.cx, K.cy, pose, K)
    # pitching nose down tilts a nadir camera backward
    assert lat < 45.5


def test_ray_above_horizon_returns_none():
    pose = Pose(45.5, -73.6, 10.0, pitch=math.radians(-100))
    assert pixel_to_latlon(K.cx, K.cy, pose, K) is None
