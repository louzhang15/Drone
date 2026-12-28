# Drone

Two separate projects:

- **Crop Scout**, a crop health payload for a PX4 quadcopter: the rest of this page and the folders `payload`, `firmware`, `ml` and `docs`.
- **EMBER**, two camera drones flown from an iPhone: [Camera-Drone](Camera-Drone/README.md). Run its commands from inside the `Camera-Drone` folder.

## Crop Scout

Onboard machine learning payload for an existing PX4 quadcopter. The drone flies a normal survey mission while a Raspberry Pi 5 with a Hailo-8L accelerator detects stressed plants and weeds, geotags each detection from MAVLink telemetry, and exports a crop health map after landing.

- Product requirements: [docs/PRD.md](docs/PRD.md)
- Knowledge graph: [graphify-out/GRAPH_REPORT.md](graphify-out/GRAPH_REPORT.md), interactive view in `graphify-out/graph.html`

### Hardware

| Part | Role |
| --- | --- |
| Holybro X500 V2 class airframe | Existing drone that carries the payload |
| Pixhawk 6C running PX4 | Flight control, GPS, failsafes |
| Raspberry Pi 5 (8 GB) | Capture, inference, geotagging, logging |
| Raspberry Pi AI HAT+ (Hailo-8L) | Runs the detector in real time |
| Raspberry Pi Camera Module 3 (wide) | Downward RGB imagery |
| ESP32-S3 (or STM32) + INA219 | Battery voltage and current, temperature |
| 5 V, 5 A buck converter | Payload power from the flight battery |

### Repository layout

```
payload/     Python service that runs on the Pi 5 (camera, detector, MAVLink, geotag, export)
firmware/    Microcontroller sketch for power and temperature telemetry
ml/          Training, export and quantization scripts for the detector
docs/        PRD and knowledge graph
```

### Quick start (bench, no drone)

```bash
cd payload
pip install -r requirements.txt
python -m pytest
# replay a video file with an ONNX model and a fixed fake position
python -m crop_scout.main --video sample.mp4 --model ../ml/runs/best.onnx --fake-gps 45.5017,-73.5673,10
```

On the drone, drop `--video` and `--fake-gps` and pass `--mavlink /dev/ttyAMA0:921600`.

### Working with Claude Code or Codex

The repo ships a [graphify](https://github.com/Graphify-Labs/graphify) knowledge graph of all code and docs (190 nodes, 378 edges, 10 communities). `CLAUDE.md` and `AGENTS.md` tell the agent to query the graph before grepping or reading files, which cut tokens per question about 7.8x on this repo in `graphify benchmark`.

One-time setup on your machine:

```bash
pip install graphifyy
graphify install --platform claude   # or: --platform codex
graphify hook install                # rebuild the code graph after each commit
```

Useful commands:

```bash
graphify query "how does a detection get its GPS position"
graphify explain "pixel_to_latlon()"
graphify path "FR-3 geotag from MAVLink" "pixel_to_latlon()" --undirected
graphify update .                    # after code changes (free, AST only)
```

After editing docs (PRD, READMEs), run `/graphify . --update` inside Claude Code so the docs are re-extracted.

### Roadmap

- [ ] Hardware integration and bench power tests (Jan 2027)
- [ ] MAVLink link and logging on the bench (Feb 2027)
- [ ] Greenhouse dataset, first model (Feb to Apr 2027)
- [ ] Hailo backend in `detector.py`
- [ ] First payload flight (Apr 26, 2027)
- [ ] Field flights and evaluation (May to Jun 2027)
- [ ] Loiter request over high-confidence detections (FR-8, stretch)
