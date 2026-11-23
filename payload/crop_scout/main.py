"""Payload main loop: frame -> detections -> geotag -> dedup -> map.

python -m crop_scout.main --mavlink /dev/ttyAMA0:921600 --model best.onnx
python -m crop_scout.main --video sample.mp4 --model best.onnx --fake-gps 45.5017,-73.5673,10
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from .dedup import Deduplicator, GeoDetection
from .export import write_geojson
from .geotag import Intrinsics, pixel_to_latlon
from .mavlink_link import FakeLink, MavlinkLink


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Crop Scout payload")
    p.add_argument("--model", required=True, help=".onnx for bench, .hef for flight")
    p.add_argument("--video", help="replay a video file in place of the camera")
    p.add_argument("--mavlink", default="/dev/ttyAMA0:921600", help="device:baud")
    p.add_argument("--fake-gps", help="lat,lon,alt for bench tests")
    p.add_argument("--hfov", type=float, default=102.0, help="camera horizontal field of view, degrees")
    p.add_argument("--out", default="flights", help="output folder")
    p.add_argument("--save-every", type=int, default=1, help="save every Nth raw frame (FR-9)")
    return p.parse_args()


def main() -> None:
    import cv2

    a = parse_args()
    run = Path(a.out) / time.strftime("%Y%m%d-%H%M%S")
    (run / "frames").mkdir(parents=True, exist_ok=True)

    if a.model.endswith(".hef"):
        from .detector import HailoDetector as Det
    else:
        from .detector import OnnxDetector as Det
    detect = Det(a.model)

    if a.fake_gps:
        lat, lon, alt = (float(x) for x in a.fake_gps.split(","))
        link = FakeLink(lat, lon, alt).start()
    else:
        dev, baud = a.mavlink.rsplit(":", 1)
        link = MavlinkLink(dev, int(baud)).start()

    if a.video:
        from .sources import video_frames as frames_fn
        frames = frames_fn(a.video)
    else:
        from .sources import picamera_frames
        frames = picamera_frames()

    dedup = Deduplicator()
    log = (run / "detections.jsonl").open("w")
    k = None
    link.send_text("crop scout ready")
    try:
        for i, frame in enumerate(frames):
            if k is None:
                h, w = frame.shape[:2]
                k = Intrinsics.from_fov(w, h, a.hfov)
            pose = link.pose()
            name = f"{i:06d}.jpg"
            if i % a.save_every == 0:
                cv2.imwrite(str(run / "frames" / name), frame)
            if pose is None:
                continue  # no fresh telemetry: keep the frame, skip geotagging
            for d in detect(frame):
                ll = pixel_to_latlon(*d.center, pose, k)
                if ll is None:
                    continue
                det = GeoDetection(ll[0], ll[1], d.cls, d.conf, name, time.time())
                dedup.add(det)
                log.write(json.dumps(det.__dict__) + "\n")
            if i % 20 == 0:
                link.send_count(len(dedup.plants))
    except KeyboardInterrupt:
        pass
    finally:
        log.close()
        out = write_geojson(dedup.confirmed(), run / "map.geojson")
        link.send_text(f"map saved: {len(dedup.confirmed())} plants")
        link.stop()
        print(f"Map written to {out}")


if __name__ == "__main__":
    main()
