"""Fine-tune a YOLO nano detector on the Crop Scout dataset, then export to ONNX.

pip install -r requirements.txt
python train.py --epochs 100
"""
import argparse

from ultralytics import YOLO


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="yolov8n.pt")
    p.add_argument("--data", default="data.yaml")
    p.add_argument("--epochs", type=int, default=100)
    p.add_argument("--imgsz", type=int, default=640)
    p.add_argument("--batch", type=int, default=16)
    a = p.parse_args()

    model = YOLO(a.model)
    model.train(
        data=a.data, epochs=a.epochs, imgsz=a.imgsz, batch=a.batch,
        project="runs", name="crop-scout",
        # aerial imagery: no fixed up direction, so flip and rotate freely
        fliplr=0.5, flipud=0.5, degrees=90, hsv_h=0.01,
    )
    metrics = model.val(data=a.data, split="test")
    print(f"test mAP@0.5 = {metrics.box.map50:.3f} (target 0.60)")
    path = model.export(format="onnx", imgsz=a.imgsz, opset=13, simplify=True)
    print(f"ONNX written to {path}")


if __name__ == "__main__":
    main()
