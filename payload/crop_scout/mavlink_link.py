"""Read position and attitude from the Pixhawk and report payload status (FR-3, FR-6).

The payload only listens and sends status. It never takes control of the aircraft (NFR-6).
"""
from __future__ import annotations

import threading
import time

from .geotag import Pose


class MavlinkLink:
    def __init__(self, device: str = "/dev/ttyAMA0", baud: int = 921600):
        from pymavlink import mavutil

        self.mav = mavutil.mavlink_connection(device, baud=baud, source_system=1, source_component=191)
        self._pose: Pose | None = None
        self._stamp = 0.0
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> "MavlinkLink":
        self.mav.wait_heartbeat(timeout=10)
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        lat = lon = alt = roll = pitch = yaw = None
        while not self._stop.is_set():
            msg = self.mav.recv_match(type=["GLOBAL_POSITION_INT", "ATTITUDE"], blocking=True, timeout=1)
            if msg is None:
                continue
            if msg.get_type() == "GLOBAL_POSITION_INT":
                lat, lon, alt = msg.lat / 1e7, msg.lon / 1e7, msg.relative_alt / 1000.0
            else:
                roll, pitch, yaw = msg.roll, msg.pitch, msg.yaw
            if None not in (lat, lon, alt, roll, pitch, yaw):
                with self._lock:
                    self._pose = Pose(lat, lon, alt, roll, pitch, yaw)
                    self._stamp = time.time()

    def pose(self, max_age_s: float = 0.5) -> Pose | None:
        """Latest pose, or None if it is older than max_age_s."""
        with self._lock:
            if self._pose is None or time.time() - self._stamp > max_age_s:
                return None
            return self._pose

    def send_count(self, n: int) -> None:
        """Show the detection count in QGroundControl's MAVLink inspector."""
        self.mav.mav.named_value_int_send(int(time.monotonic() * 1000) & 0xFFFFFFFF, b"cs_dets", n)

    def send_text(self, text: str) -> None:
        self.mav.mav.statustext_send(6, text.encode()[:50])


class FakeLink:
    """Fixed pose for bench tests without a flight controller."""

    def __init__(self, lat: float, lon: float, alt: float):
        self._pose = Pose(lat, lon, alt)

    def start(self) -> "FakeLink":
        return self

    def stop(self) -> None:
        pass

    def pose(self, max_age_s: float = 0.5) -> Pose:
        return self._pose

    def send_count(self, n: int) -> None:
        pass

    def send_text(self, text: str) -> None:
        print(f"[status] {text}")
