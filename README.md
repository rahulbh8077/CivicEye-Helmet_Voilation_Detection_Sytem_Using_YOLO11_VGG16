# CIVIC EYE

CIVIC EYE measures traffic flow and surfaces potential rider-level helmet violations for human review. It processes uploaded videos and images, local webcams, and RTSP camera streams. The dashboard presents actual observations and confirmed events from SQLite, with CSV, Excel and PDF exports.

## Installation

Use Python 3.10 or 3.11. In Windows PowerShell, run these commands from the project root.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On Linux, run the following.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). For a CPU-only installation, install PyTorch and torchvision with `python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu` before installing the project requirements. For NVIDIA, select your operating system and driver-compatible CUDA build in the [PyTorch installer](https://pytorch.org/get-started/locally/). Run its generated command in the project environment before installing the requirements. The settings page shows the selected device, CUDA availability and GPU name. Start with YOLO11n, a smaller image size and inference every frame on CPU, then adjust to fit the source and hardware.

## Architecture and workflow

| Directory | Responsibility |
| --- | --- |
| `config/` | YAML defaults, validation and overrides |
| `models/` | Ultralytics YOLO11 detections, ByteTrack, head crops and helmet predictions |
| `core/` | Device selection, capture, data flow, rider association, counting and event confirmation |
| `database/` | SQLite schema, transactions and session summaries |
| `dashboard/` | Streamlit pages, Plotly charts and review tools |
| `training/` | YOLO dataset preparation, training and evaluation |
| `utils/` | Image handling, validation, annotation, exports and logging |
| `tests/` | Synthetic unit tests and opt-in integration tests |

A shared vehicle model detects cars, trucks, buses, bicycles, motorcycles and people. ByteTrack assigns source-session IDs. The rider association uses lower-body overlap, relative position and recent associations to allow multiple riders on a bike. The helmet detector evaluates a head region for each reliable association. Low confidence, inadequate crop quality or missing helmet predictions lead to UNKNOWN. Confirmed NO_HELMET events require repeated observations and are stored individually by rider. Evidence joins the original source frame with its annotated copy.

## Dashboard and counting

- **Dashboard Overview** shows counts, hardware, session status, compliance and recent confirmed events.
- **Live Surveillance** accepts a local webcam index or an RTSP URL for a camera you can access. Enter a separate camera label for reports. Choose Balanced, Faster, More detail, or Custom live processing. Faster analyzes smaller images and fewer frames, which reduces CPU work but can miss brief helmet observations. Close other apps using the webcam, and use **Stop processing** to release it. RTSP reconnect attempts are bounded.
- **Video Analysis** accepts MP4, AVI, MOV and MKV where the installed OpenCV backend can decode them. Accurate mode keeps up to 1280 pixels and uses a lower vehicle threshold to recover small motorcycles and riders in portrait traffic clips; it is slower on CPU. Balanced and Faster modes reduce the resolution or analyzed frames. Small, blurred heads may still be classified UNKNOWN and require review. The dashboard displays sampled frames and progress. The optional H.264 MP4 plays in the dashboard and can be downloaded. Original video browser playback depends on its codec.
- **Image Analysis** accepts JPEG, PNG and WebP. It shows detections and potential violations for the uploaded image without creating traffic-session records.
- **Vehicle Analytics** shows event totals, traffic flow, vehicle mix and line crossing direction. Charts aggregate recorded processing times in UTC.
- **Helmet Violations** shows confirmed rider records and trends. Compliance uses helmet riders divided by reliably classified riders. Unknown riders are excluded from the denominator.
- **Evidence Records** is protected by the `TRAFFIC_EVIDENCE_PASSWORD` environment variable. Set a strong password in `.env` and restart to enable review. Keep database and evidence directories accessible only to authorized local users. Review evidence before acting on it.
- **Reports & Exports** exports actual session data and includes a chart in the PDF. **Model Configuration** and **System Settings** apply overrides to the current browser session. Edit `config/model_config.yaml` for persistent defaults.

Choose unique tracks, line crossing, or zone entry before starting a video or live source. Coordinates are normalized from 0 to 1, with the origin at the top left. The positive direction is the side with positive signed cross product of the directed line and the point. Line mode counts once per track and direction. Zone mode counts each track once, including tracks first seen inside the zone. Use distinct points in polygon order.

Evidence is stored by UTC date in `data/evidence`. Retention is applied when the capture or evidence page runs, and SQLite retains metadata after an image expires.

## Models and training

Official `yolo11n.pt`, `yolo11s.pt`, or `yolo11m.pt` can be placed in the project root or `weights/` and selected in the YAML. With the default model name, the app also checks `weights/` before downloading official YOLO11n weights on first use. A custom detector must use the supported vehicle and person class names. The COCO motorcycle class covers motorcycles and scooters. Separate scooter classification needs a specialized model.

Supply `weights/helmet_best.pt` trained for the `helmet` and `no_helmet` classes. The optional `weights/head_best.pt` detects `head` within the upper portion of the rider crop. Without head weights, the application uses the upper rider crop with minimum size and sharpness checks. Obtain checkpoints from sources you trust. Training data and specialized weights are supplied separately.

Use a dataset layout with `data.yaml`, `images/train`, `images/val`, `images/test` and corresponding `labels/` directories. For a dataset YAML at the dataset root, use this configuration.

```yaml
path: .
train: images/train
val: images/val
test: images/test
names:
  0: helmet
  1: no_helmet
```

Use head-region images for helmet training and upper rider crops for optional head training. Label each visible head accurately and keep camera scenes separated across splits. Use an empty label file for a negative image. Record dataset licenses and attribution as described in `datasets/README.md`.

```shell
python -m training.prepare_dataset --data datasets/helmet_dataset/data.yaml
python -m training.train_helmet --epochs 100 --batch 16 --imgsz 640 --patience 20 --lr 0.001
python -m training.train_head --data datasets/head_dataset/data.yaml
python -m training.validate_model --weights weights/helmet_best.pt
python -m training.evaluate_model --weights weights/helmet_best.pt --split test
```

Copy the best checkpoint reported by training into `weights/helmet_best.pt` or `weights/head_best.pt`. Evaluation prints precision, recall, F1, mAP50 and mAP50-95 and saves confusion-matrix plots. Tune thresholds against a labeled validation dataset that reflects the operating cameras.

## Testing and deployment

Run `python -m pytest -v`. Integration tests activate when `TRAFFIC_TEST_VEHICLE_WEIGHTS` and `TRAFFIC_TEST_VIDEO` point to local test assets. Set `TRAFFIC_TEST_HELMET_WEIGHTS` to verify a specialized checkpoint. Test videos should supply at least three readable frames.

Run `docker compose up --build` for the optional CPU container. Compose binds the dashboard to loopback and mounts the database, evidence, output and weights directories. Webcam passthrough is host-specific. RTSP must be reachable from the container. GPU containers require the NVIDIA Container Toolkit, a compatible CUDA PyTorch image and explicit GPU allocation. Use OS or infrastructure access controls before exposing any deployment beyond loopback.

## Known limitations

Track IDs are session-scoped and may change after occlusion. Geometry-based rider association and evidence cooldown can be ambiguous in dense traffic. Camera perspective, sharpness, lighting and frame skipping affect accuracy. Helmet detection needs representative data and calibrated weights. The annotated MP4 contains video frames without source audio. The current live view shows the latest processed frame and its detections.

Potential future work includes calibrating rider association per camera, benchmarking dense traffic scenes, and adding operator review workflows for deployments that need managed accounts.
