"""Frame sources: the Pi camera in flight, a video file on the bench."""
from __future__ import annotations

from typing import Iterator

import numpy as np


def picamera_frames(width: int = 2304, height: int = 1296) -> Iterator[np.ndarray]:
    from picamera2 import Picamera2

    cam = Picamera2()
    cam.configure(cam.create_video_configuration(main={"size": (width, height), "format": "BGR888"}))
    # Short exposure limits motion and vibration blur
    cam.set_controls({"ExposureTime": 1000, "AnalogueGain": 2.0})
    cam.start()
    try:
        while True:
            yield cam.capture_array()
    finally:
        cam.stop()


def video_frames(path: str) -> Iterator[np.ndarray]:
    import cv2

    cap = cv2.VideoCapture(path)
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                return
            yield frame
    finally:
        cap.release()
