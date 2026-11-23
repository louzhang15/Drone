import numpy as np

from crop_scout.detector import decode_yolov8


def test_decode_keeps_best_box_and_scales():
    # 2 candidate boxes, 3 classes; second overlaps first with lower score
    out = np.zeros((1, 7, 2), dtype=np.float32)
    out[0, :4, 0] = [320, 320, 100, 100]
    out[0, 4:, 0] = [0.1, 0.9, 0.0]
    out[0, :4, 1] = [322, 322, 100, 100]
    out[0, 4:, 1] = [0.1, 0.6, 0.0]
    dets = decode_yolov8(out, 2.0, 1.0, 0.35)
    assert len(dets) == 1
    d = dets[0]
    assert d.cls == "stressed"
    assert d.center == (640.0, 320.0)


def test_decode_drops_low_confidence():
    out = np.zeros((1, 7, 1), dtype=np.float32)
    out[0, :4, 0] = [10, 10, 5, 5]
    out[0, 4:, 0] = [0.2, 0.1, 0.1]
    assert decode_yolov8(out, 1, 1, 0.35) == []
