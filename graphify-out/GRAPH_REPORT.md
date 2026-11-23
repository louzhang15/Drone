# Graph Report - drone  (2026-11-23)

## Corpus Check
- Corpus is ~4,702 words - fits in a single context window. You may not need a graph.

## Summary
- 190 nodes · 378 edges · 10 communities
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 59 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- PRD Scope and Schedule
- Payload Main Loop and Dedup
- Geotagging Math
- Detector and Decoding
- Autopilot and Flight Safety
- MAVLink Status Link
- Model Training and Hailo
- Bench Fake Telemetry
- Camera Frame Sources
- Dataset Config

## God Nodes (most connected - your core abstractions)
1. `PRD: Edge-ML Crop Scout Drone` - 58 edges
2. `main()` - 19 edges
3. `pixel_to_latlon()` - 17 edges
4. `Pose` - 16 edges
5. `MavlinkLink` - 14 edges
6. `Deduplicator` - 13 edges
7. `FakeLink` - 12 edges
8. `decode_yolov8()` - 11 edges
9. `HailoDetector` - 9 edges
10. `distance_m()` - 9 edges

## Surprising Connections (you probably didn't know these)
- `Deduplicator` --implements--> `FR-4 merge duplicate detections`  [INFERRED]
  payload/crop_scout/dedup.py → docs/PRD.md
- `pixel_to_latlon()` --implements--> `NFR-7 geotag accuracy 1.5 m`  [INFERRED]
  payload/crop_scout/geotag.py → docs/PRD.md
- `names` --implements--> `Classes: healthy, stressed, weed`  [INFERRED]
  ml/data.yaml → docs/PRD.md
- `Train and quantize (Feb-Apr 2027)` --references--> `main()`  [INFERRED]
  docs/PRD.md → ml/train.py
- `main()` --references--> `mAP@0.5 at least 0.60`  [INFERRED]
  ml/train.py → docs/PRD.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Onboard frame-to-map flow** — payload_crop_scout_sources_picamera_frames, payload_crop_scout_detector_onnxdetector, payload_crop_scout_geotag_pixel_to_latlon, payload_crop_scout_dedup_deduplicator_add, payload_crop_scout_export_write_geojson [INFERRED 0.95]
- **Model build pipeline** — docs_prd_ml_dataset, docs_prd_ml_labelling, docs_prd_ml_yolo, docs_prd_ml_int8, docs_prd_ml_hailo_dfc [EXTRACTED 1.00]

## Communities (10 total, 0 thin omitted)

### Community 0 - "PRD Scope and Schedule"
Cohesion: 0.07
Nodes (42): PRD: Edge-ML Crop Scout Drone, X500 V2 airframe, Airspace check per site, FR-2 onboard 3-class detection, FR-4 merge duplicate detections, FR-5 export GeoJSON map, FR-9 save raw frames, Onboard bench tests (Mar-Apr 2027) (+34 more)

### Community 1 - "Payload Main Loop and Dedup"
Cohesion: 0.17
Nodes (12): Deduplicator, GeoDetection, Plant, to_geojson(), write_geojson(), main(), parse_args(), det() (+4 more)

### Community 2 - "Geotagging Math"
Cohesion: 0.23
Nodes (12): FR-3 geotag from MAVLink, _body_to_ned(), distance_m(), Intrinsics, pixel_to_latlon(), Pose, test_center_pixel_is_below_drone(), test_image_right_is_east_when_facing_north() (+4 more)

### Community 3 - "Detector and Decoding"
Cohesion: 0.19
Nodes (7): decode_yolov8(), Detection, nms(), OnnxDetector, Payload Python deps (numpy, opencv, onnxruntime, pymavlink, pyserial), test_decode_drops_low_confidence(), test_decode_keeps_best_box_and_scales()

### Community 4 - "Autopilot and Flight Safety"
Cohesion: 0.13
Nodes (13): FR-7 MCU power telemetry 10 Hz, PX4 geofence and return-to-home, MAVLink protocol, Payload microcontroller (ESP32-S3/STM32), TinyML gate (stretch), NFR-6 payload failure isolation, Pixhawk 6C flight controller, PX4 autopilot (+5 more)

### Community 5 - "MAVLink Status Link"
Cohesion: 0.13
Nodes (3): FR-6 payload status to QGC, QGroundControl ground station, MavlinkLink

### Community 6 - "Model Training and Hailo"
Cohesion: 0.15
Nodes (9): AI HAT+ (Hailo-8L) accelerator, mAP@0.5 at least 0.60, Hailo Dataflow Compiler, NFR-1 10 fps at 640 px, ML pipeline README, Compile best.hef with 500+ calibration frames, ML deps (ultralytics, onnx, onnxruntime), main() (+1 more)

### Community 7 - "Bench Fake Telemetry"
Cohesion: 0.17
Nodes (5): FR-8 loiter request (not started), FakeLink, Crop Scout README, Bench quick start (video + fake GPS), Roadmap

### Community 8 - "Camera Frame Sources"
Cohesion: 0.28
Nodes (5): Camera Module 3 nadir camera, FR-1 capture 5 fps, Risk: vibration blur, picamera_frames(), video_frames()

### Community 9 - "Dataset Config"
Cohesion: 0.22
Nodes (8): names, 0, 1, 2, path, test, train, val

## Knowledge Gaps
- **7 isolated node(s):** `NFR-2 latency 150 ms`, `NFR-5 flight time loss 20%`, `NFR-8 boot to ready 60 s`, `Stressed-plant recall 80%`, `Open questions: which drone, which task, budget, sites` (+2 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 50 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PRD: Edge-ML Crop Scout Drone` connect `PRD Scope and Schedule` to `Geotagging Math`, `Autopilot and Flight Safety`, `MAVLink Status Link`, `Model Training and Hailo`, `Bench Fake Telemetry`, `Camera Frame Sources`?**
  _High betweenness centrality (0.528) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `main()` (e.g. with `FR-9 save raw frames` and `.add()`) actually correct?**
  _`main()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `NFR-2 latency 150 ms`, `NFR-5 flight time loss 20%`, `NFR-8 boot to ready 60 s` to the rest of the system?**
  _7 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `PRD Scope and Schedule` be split into smaller, more focused modules?**
  _Cohesion score 0.07293868921775898 - nodes in this community are weakly interconnected._
- **Why does `main()` connect `Payload Main Loop and Dedup` to `PRD Scope and Schedule`, `Geotagging Math`, `Detector and Decoding`, `MAVLink Status Link`, `Bench Fake Telemetry`, `Camera Frame Sources`?**
  _High betweenness centrality (0.125) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `pixel_to_latlon()` (e.g. with `FR-3 geotag from MAVLink` and `NFR-7 geotag accuracy 1.5 m`) actually correct?**
  _`pixel_to_latlon()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Autopilot and Flight Safety` be split into smaller, more focused modules?**
  _Cohesion score 0.1323529411764706 - nodes in this community are weakly interconnected._