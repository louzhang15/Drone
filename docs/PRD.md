# PRD: Edge-ML Crop Scout Drone

Living version: https://claude.ai/artifact/3ykutXy6SsipEHTXPWSVeW (Nov 23, 2026)

## Project description

Crop Scout adds an onboard machine learning payload to an existing off-the-shelf quadcopter so it can find stressed plants and weeds on urban farm beds in real time, without sending video to the cloud. The drone flies a normal autopilot survey mission; a companion processor runs an object detection model on the camera feed, geotags each detection with the autopilot's GPS position, and builds a crop health map that a grower reads after landing.

The airframe and flight controller are bought, not built. The project's own work is the payload: a microprocessor board for vision inference, a microcontroller for sensors and power monitoring, the trained model, and the software that ties them to the autopilot over MAVLink.

The base platform is a PX4 development quadcopter (Holybro X500 V2 class with a Pixhawk flight controller), because it is open, documented and built to carry a companion computer.

## Problem, goals and non-goals

Growers on rooftop and community plots spot disease, water stress and weeds by walking every bed, which is slow and catches problems late. A drone that flags problem plants during a 10 minute flight lets them act on specific beds the same day.

Goals

1. Detect at least three classes on board in real time: healthy plant, stressed plant (yellowing, wilting, spots), weed.
2. Geotag every detection and export a map (GeoJSON plus an image gallery) within 5 minutes of landing.
3. Run all inference on the drone's own processors, with no network link needed in flight.
4. Leave the drone's flight safety untouched: the payload can fail without affecting the autopilot.

Non-goals

- Designing or building an airframe, motors or a flight controller.
- Fully autonomous flight decisions by the ML model (it can request a loiter, never take control).
- Plant disease diagnosis to the species or pathogen level.
- Beyond visual line of sight operations.

## Users and use cases

| User | Need | Use case |
| --- | --- | --- |
| Grower or farm coordinator | Know which beds need attention today | Reviews the post-flight map and walks only to flagged beds |
| Drone operator (certified pilot) | Fly a safe, repeatable survey | Loads a saved mission, monitors payload status on the ground station |
| ML developer (project team) | Collect data and improve the model | Pulls raw images and logs after each flight, relabels, retrains |

Core flow: plan survey in QGroundControl, take off, payload detects and geotags in flight, land, open the map.

## System architecture and hardware

The payload splits work across two processors: a microprocessor board runs Linux and the neural network, and a microcontroller handles real-time sensing and power. The flight controller stays in charge of flight; the payload only reads its telemetry and can send a loiter request.

```
Camera Module 3 --CSI--> Raspberry Pi 5 + AI HAT+ <--MAVLink/UART--> Pixhawk 6C (PX4) <--radio--> QGroundControl
Microcontroller --UART--> Raspberry Pi 5 --after landing--> Post-flight map (GeoJSON + gallery)
```

| Component | Role | Assumed part | Link to rest of system | Code |
| --- | --- | --- | --- | --- |
| Airframe | Carries the payload | Holybro X500 V2 class (PX4) | Mounts payload on its rails | |
| Flight controller | Stabilization, GPS, missions, failsafes | Pixhawk 6C running PX4 | MAVLink over UART to companion board | `payload/crop_scout/mavlink_link.py` |
| Companion microprocessor | Capture, inference, geotagging, logging | Raspberry Pi 5 (8 GB) | Reads MAVLink and MCU | `payload/crop_scout/main.py` |
| AI accelerator | Real-time detection | Raspberry Pi AI HAT+ (Hailo-8L) | PCIe to the Pi 5 | `payload/crop_scout/detector.py` |
| Camera | Downward RGB imagery | Camera Module 3 (wide), fixed nadir mount | CSI to the Pi 5 | `payload/crop_scout/sources.py` |
| Microcontroller | Battery voltage and current, temperature, LED | ESP32-S3 or STM32 + INA219 | UART to the Pi 5 | `firmware/mcu/mcu.ino`, `payload/crop_scout/mcu_link.py` |
| Power | Clean 5 V from the flight battery | 5 V, 5 A buck with current sensor | From the power module | |
| Ground station | Mission planning, payload status | QGroundControl | Telemetry radio | |

## ML pipeline

1. Data collection: fly over real beds at 5 to 15 m, save raw frames with GPS tags. Target 2,000+ labelled images. Public plant datasets for pretraining only.
2. Labelling: bounding boxes in Label Studio or Roboflow for healthy, stressed, weed. Two people label a shared 10% sample.
3. Training: fine-tune a YOLO nano or small model at 640 px. Split by flight date. (`ml/train.py`)
4. Optimization: ONNX export, INT8 quantization with a calibration set, Hailo Dataflow Compiler. Compare accuracy before and after. (`ml/README.md`)
5. Onboard inference: frames in, detections out, dedup across frames, project box centres to ground coordinates. (`geotag.py`, `dedup.py`)
6. Post-flight: GeoJSON, image gallery, flight log. Low-confidence frames feed the next labelling round. (`export.py`)

Stretch: TinyML vegetation classifier on the ESP32-S3 that gates the big model.

## Requirements

| ID | Requirement | Priority | Code |
| --- | --- | --- | --- |
| FR-1 | Capture downward images at 5 fps or more | Must | `sources.py` |
| FR-2 | Onboard detection for 3 classes | Must | `detector.py` |
| FR-3 | Tag each detection with GPS, altitude, timestamp from MAVLink | Must | `mavlink_link.py`, `geotag.py` |
| FR-4 | Merge duplicate detections across frames | Must | `dedup.py` |
| FR-5 | Export GeoJSON map and gallery after landing | Must | `export.py` |
| FR-6 | Payload status to QGroundControl | Should | `mavlink_link.py` |
| FR-7 | MCU reports voltage, current, temperature at 10 Hz | Should | `firmware/mcu/mcu.ino` |
| FR-8 | Loiter request over high-confidence stressed plant | Could | not started |
| FR-9 | Save all raw frames for retraining | Must | `main.py` |

| ID | Requirement | Target |
| --- | --- | --- |
| NFR-1 | Inference throughput | 10 fps or more at 640 px |
| NFR-2 | Frame to detection latency | 150 ms or less |
| NFR-3 | Payload mass including mount | 350 g or less |
| NFR-4 | Payload power draw | 15 W or less average |
| NFR-5 | Flight time lost to payload | 20% or less |
| NFR-6 | Failure isolation | Autopilot flies and lands normally if payload fails |
| NFR-7 | Geotag accuracy | Within 1.5 m at 10 m altitude |
| NFR-8 | Boot to ready | 60 s or less |

## Success metrics

| Metric | Target for v1 | How measured |
| --- | --- | --- |
| mAP@0.5 on test flights | 0.60 or more | Held-out flights labelled by hand |
| Recall on stressed plants | 80% or more | Ground-truth walk of 3 test beds |
| INT8 accuracy loss | 3 mAP points or less | FP32 versus INT8 on the same test set |
| Onboard throughput | 10 fps or more | Inference service log |
| Map ready after landing | 5 min or less | Stopwatch over 5 flights |
| Grower usefulness | 4 of 5 flagged beds worth checking | Grower review of 3 maps |

## Safety and regulatory

The drone with payload weighs well over 250 g, so it must be registered and marked with Transport Canada, and the pilot must hold a valid drone pilot certificate (https://tc.canada.ca/en/aviation/drone-safety/new-rules-drones-canada). Basic operations need uncontrolled airspace, visual line of sight and 30 m from bystanders; controlled airspace near Montreal-Trudeau or flights near people need the Advanced certificate. Recurrent training is due within 24 months of the certificate.

- [ ] Register the drone and mark the registration number
- [ ] Confirm each site's airspace class before flying
- [ ] Written permission from each property owner or farm
- [ ] Bench test payload crash and power loss with props off (NFR-6)
- [ ] First flights in an open field before any rooftop
- [ ] Geofence and return-to-home set in PX4 for every mission
- [ ] Blur or delete images of people captured by accident

## Milestones

| Milestone | Dates (2027) |
| --- | --- |
| Hardware integration | Jan 5 to Jan 31 |
| Autopilot link, logging | Jan 18 to Feb 21 |
| Greenhouse data | Feb 1 to Mar 14 |
| Train and quantize model | Feb 22 to Apr 4 |
| Onboard bench tests | Mar 22 to Apr 25 |
| First payload flight | Apr 26 |
| Field flights, evaluation | May 3 to Jun 13 |
| v1 demo to grower | Jun 14 |

## Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Few labelled stressed-plant images | Low recall | Collect early, greenhouse images, augment |
| Montreal winter, no outdoor crops until May | Data collection slips | Indoor greenhouse data first, bench test in winter |
| Quantization drops accuracy | Misses on device | Quantization-aware training, FP32 fallback for comparison |
| Payload mass cuts flight time | Shorter surveys | Weigh early, lighter board or battery if NFR-3 fails |
| Vibration blurs images | Poor detections | Damped mount, fast shutter |
| Payload brownout | Lost data | Separate regulator, MCU monitors voltage, autopilot powered independently |

## Open questions

- Which drone does the team already own? A closed consumer drone changes the design to a phone or laptop running inference through the vendor SDK.
- Is crop health the target task, or another (people counting, landing pad detection, inspection)?
- Team size and parts budget.
- Which farm sites, and in what airspace?
