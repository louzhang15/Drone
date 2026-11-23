"""Read power and temperature telemetry from the microcontroller (FR-7).

The MCU sends one JSON object per line at 10 Hz, for example:
{"v": 15.82, "a": 1.94, "w": 30.7, "t": 41.5}
"""
from __future__ import annotations

import json
import threading


class McuLink:
    def __init__(self, port: str = "/dev/ttyAMA2", baud: int = 115200, low_voltage: float = 14.0):
        import serial

        self.ser = serial.Serial(port, baud, timeout=1)
        self.low_voltage = low_voltage
        self.latest: dict = {}
        self._stop = threading.Event()
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self) -> None:
        while not self._stop.is_set():
            line = self.ser.readline()
            if not line:
                continue
            try:
                self.latest = json.loads(line)
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue

    def low_power(self) -> bool:
        v = self.latest.get("v")
        return v is not None and v < self.low_voltage

    def stop(self) -> None:
        self._stop.set()
