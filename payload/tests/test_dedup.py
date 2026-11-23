from crop_scout.dedup import Deduplicator, GeoDetection
from crop_scout.export import to_geojson


def det(lat, lon, cls="stressed", conf=0.5, frame="f.jpg"):
    return GeoDetection(lat, lon, cls, conf, frame, 0.0)


def test_same_plant_across_frames_merges():
    d = Deduplicator(radius_m=0.75)
    d.add(det(45.5, -73.6, conf=0.4, frame="a.jpg"))
    d.add(det(45.500003, -73.6, conf=0.9, frame="b.jpg"))  # about 0.33 m north
    assert len(d.plants) == 1
    p = d.plants[0]
    assert p.hits == 2 and p.best_frame == "b.jpg" and p.conf == 0.9


def test_far_detections_stay_separate():
    d = Deduplicator(radius_m=0.75)
    d.add(det(45.5, -73.6))
    d.add(det(45.50002, -73.6))  # about 2.2 m north
    assert len(d.plants) == 2


def test_different_classes_never_merge():
    d = Deduplicator()
    d.add(det(45.5, -73.6, cls="weed"))
    d.add(det(45.5, -73.6, cls="stressed"))
    assert len(d.plants) == 2


def test_geojson_uses_lon_lat_order():
    d = Deduplicator()
    d.add(det(45.5, -73.6))
    d.add(det(45.5, -73.6))
    fc = to_geojson(d.confirmed())
    assert fc["features"][0]["geometry"]["coordinates"] == [-73.6, 45.5]
