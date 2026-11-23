"""Object detector backends.

OnnxDetector runs a YOLOv8-style ONNX export on the CPU (bench tests, FP32 baseline).
HailoDetector is the flight backend for the AI HAT+; fill it in once the .hef is compiled.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import CLASSES


@dataclass
class Detection:
    x1: float
    y1: float
    x2: float
    y2: float
    cls: str
    conf: float

    @property
    def center(self) -> tuple[float, float]:
        return (self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2


def nms(boxes: np.ndarray, scores: np.ndarray, iou: float = 0.5) -> list[int]:
    order = scores.argsort()[::-1]
    keep: list[int] = []
    while order.size:
        i = order[0]
        keep.append(int(i))
        xx1 = np.maximum(boxes[i, 0], boxes[order[1:], 0])
        yy1 = np.maximum(boxes[i, 1], boxes[order[1:], 1])
        xx2 = np.minimum(boxes[i, 2], boxes[order[1:], 2])
        yy2 = np.minimum(boxes[i, 3], boxes[order[1:], 3])
        inter = np.clip(xx2 - xx1, 0, None) * np.clip(yy2 - yy1, 0, None)
        area = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
        ious = inter / (area[i] + area[order[1:]] - inter + 1e-9)
        order = order[1:][ious < iou]
    return keep


def decode_yolov8(out: np.ndarray, scale_x: float, scale_y: float, conf_thres: float) -> list[Detection]:
    """out: (1, 4 + num_classes, N) with cx, cy, w, h in model input pixels."""
    pred = out[0].T
    scores = pred[:, 4:]
    cls_idx = scores.argmax(1)
    conf = scores.max(1)
    m = conf >= conf_thres
    if not m.any():
        return []
    cx, cy, w, h = pred[m, 0], pred[m, 1], pred[m, 2], pred[m, 3]
    boxes = np.stack([(cx - w / 2) * scale_x, (cy - h / 2) * scale_y, (cx + w / 2) * scale_x, (cy + h / 2) * scale_y], 1)
    keep = nms(boxes, conf[m])
    return [Detection(*boxes[i].tolist(), CLASSES[int(cls_idx[m][i])], float(conf[m][i])) for i in keep]


class OnnxDetector:
    def __init__(self, model_path: str, input_size: int = 640, conf_thres: float = 0.35):
        import onnxruntime as ort

        self.session = ort.InferenceSession(model_path, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.size = input_size
        self.conf_thres = conf_thres

    def __call__(self, frame_bgr: np.ndarray) -> list[Detection]:
        import cv2

        h, w = frame_bgr.shape[:2]
        img = cv2.resize(frame_bgr, (self.size, self.size))[:, :, ::-1]
        x = np.ascontiguousarray(img.transpose(2, 0, 1)[None], dtype=np.float32) / 255.0
        out = self.session.run(None, {self.input_name: x})[0]
        return decode_yolov8(out, w / self.size, h / self.size, self.conf_thres)


class HailoDetector:
    """Flight backend. Load a compiled .hef with hailo_platform and reuse decode_yolov8 on its output."""

    def __init__(self, hef_path: str, conf_thres: float = 0.35):
        raise NotImplementedError("Hailo backend: compile the model with the Hailo Dataflow Compiler, then implement here.")
