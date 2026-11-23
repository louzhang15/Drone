# ML pipeline

1. Collect frames with the payload (`flights/<run>/frames`), label in Label Studio or Roboflow, export YOLO format to `datasets/crop-scout`.
2. Train and export: `python train.py` writes `runs/crop-scout/weights/best.onnx`.
3. Bench test the FP32 model: `python -m crop_scout.main --video sample.mp4 --model best.onnx --fake-gps 45.5,-73.6,10` from `payload/`.
4. Quantize and compile for the Hailo-8L with the Hailo Dataflow Compiler (x86 Linux host): parse the ONNX, optimize to INT8 with 500+ calibration frames from real flights, compile to `best.hef`.
5. Compare test mAP between FP32 and INT8; the PRD allows a drop of 3 points or less.
6. Copy `best.hef` to the Pi and run `python -m crop_scout.main --model best.hef`.

Low-confidence frames from each flight go back to step 1 as the review queue.
