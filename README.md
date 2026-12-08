# CIVIC EYE — Helmet Violation Detection System

**Real-Time Traffic Flow Analytics & Two-Wheeler Rider Helmet Violation Detection using YOLO11, ByteTrack, PyTorch, OpenCV, and Streamlit**

![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.5%2B-EE4C2C?logo=pytorch&logoColor=white)
![YOLO11](https://img.shields.io/badge/Ultralytics-YOLO11-00FFFF)
![Streamlit](https://img.shields.io/badge/Streamlit-1.49%2B-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-WAL%20%2F%20Transactions-003B57?logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose%20Ready-2496ED?logo=docker&logoColor=white)

**CIVIC EYE** is an end-to-end computer vision and traffic surveillance platform for **automated motorcycle helmet violation detection**, **multi-object vehicle tracking**, and **traffic flow counting**. It processes uploaded videos, single images, local webcams, and live RTSP IP camera streams, storing verified observations and side-by-side visual evidence in SQLite with **CSV, Excel (`.xlsx`), and PDF** reporting.

### Key Highlights

- **Multi-Source Inference:** Supports live webcams, RTSP streams, batch video files (`MP4`, `AVI`, `MOV`, `MKV`), and single-image inspection (`JPEG`, `PNG`, `WebP`).
- **Rider-to-Motorcycle Association:** Geometrically pairs riders and pillion passengers with motorcycles using lower-body overlap and temporal tracking history.
- **Temporal Violation Confirmation:** Uses a sliding-window (`helmet_window`) confirmation threshold (`confirmation_frames`) and cooldown to minimize false positives.
- **Interactive Analytics & Exports:** 10-page dark-themed Streamlit dashboard with Plotly charts, password-protected evidence review, and CSV/Excel/PDF exports.

---

## Table of Contents

- [Sample Image Analysis](#sample-image-analysis)
- [System Architecture](#system-architecture)
- [Detection & Violation Pipeline](#detection--violation-pipeline)
- [Violation Confirmation State Machine](#violation-confirmation-state-machine)
- [Database Schema](#database-schema)
- [Default Thresholds & Parameters](#default-thresholds--parameters)
- [Installation](#installation)
- [Dashboard & Counting Modes](#dashboard--counting-modes)
- [Models & Training Workflow](#models--training-workflow)
- [Testing & Deployment](#testing--deployment)
- [Project Structure](#project-structure)
- [Known Limitations](#known-limitations)

---

## Sample Image Analysis

Side-by-side **Image Analysis** results from the dashboard showing motorcycle detection, rider association, and helmet classification (`HELMET`):

| Front-Facing Rider (`Image_00003.jpg`) | Rear-Facing Rider (`Image_00063.jpg`) |
| --- | --- |
| ![CIVIC EYE front-facing motorcycle rider helmet detection result using YOLO11](assets/docs/image-analysis-sample-1.jpg) | ![CIVIC EYE rear-facing motorcycle rider helmet detection result using YOLO11](assets/docs/image-analysis-sample-2.jpg) |

---

## System Architecture

```mermaid
flowchart TB
    subgraph Inputs["Video & Image Sources"]
        CAM["Local Webcam"]
        RTSP["RTSP Stream"]
        VID["Uploaded Video\n(MP4 / AVI / MOV / MKV)"]
        IMG["Single Image\n(JPEG / PNG / WebP)"]
    end

    subgraph Core["Core Processing (core/)"]
        DEV["Device Manager\n(CUDA / CPU fallback)"]
        VP["Video Processor\n& Frame Sampling"]
        PIPE["Detection Pipeline\n(Pipeline.process)"]
        ASSOC["Rider Association\n(Lower-body overlap & proximity)"]
        COUNT["Counting Engine\n(Tracks / Line / Zone)"]
        VIOL["Violation Engine\n(Sliding window & cooldown)"]
        EV["Event Manager\n(Evidence & Retention)"]
    end

    subgraph Models["Model Inference (models/)"]
        VEH["Vehicle & Person Detector\n(YOLO11n / s / m)"]
        TRK["Multi-Object Tracker\n(ByteTrack)"]
        HEAD["Head Crop / Detector\n(Optional head_best.pt)"]
        HELM["Helmet Classifier\n(helmet_best.pt)"]
    end

    subgraph Storage["Persistence (database/ & data/)"]
        DB[("SQLite Database\ntraffic_ai.db")]
        EVID[("Evidence Store\ndata/evidence/")]
        OUT[("Annotated Exports\ndata/output/")]
    end

    subgraph UI["Streamlit Dashboard (dashboard/)"]
        OV["Overview & Live Monitor"]
        AN["Vehicle Analytics & Violations"]
        REC["Evidence Records\n(Password Protected)"]
        EXP["Reports & Exports\n(CSV / XLSX / PDF)"]
    end

    CAM & RTSP & VID --> VP --> PIPE
    IMG --> PIPE
    DEV --> PIPE
    PIPE --> VEH --> TRK --> ASSOC
    ASSOC --> COUNT
    ASSOC --> HEAD --> HELM --> VIOL
    VIOL --> EV
    COUNT & VIOL --> DB
    EV --> EVID
    VP --> OUT
    DB & EVID & OUT --> OV & AN & REC & EXP
```

---

## Detection & Violation Pipeline

Each frame passes through `Pipeline.process()` in `core/detection_pipeline.py` with automatic CUDA-to-CPU fallback (`_on_device`) if GPU memory is exhausted:

```mermaid
sequenceDiagram
    autonumber
    participant Src as Frame Source
    participant Det as YOLO11 Vehicle/Person
    participant Trk as ByteTrack
    participant Assoc as RiderAssociation
    participant Head as Head Crop / Detector
    participant Helm as Helmet Classifier
    participant Viol as ViolationEngine
    participant Store as SQLite & Evidence

    Src->>Det: Frame (imgsz=640, conf=0.35, iou=0.50)
    Det->>Trk: Raw detections
    Trk->>Assoc: Tracked vehicles & people
    Assoc->>Assoc: Match riders to motorcycles via lower-body overlap & history
    loop For each associated rider
        Assoc->>Head: Extract upper rider / head crop
        Head->>Helm: Evaluate crop (imgsz=256)
        alt Low confidence or poor crop
            Helm-->>Viol: UNKNOWN
        else Helmet detected (>= 0.50)
            Helm-->>Viol: HELMET
        else No helmet detected (>= 0.65)
            Helm-->>Viol: NO_HELMET
        end
        Viol->>Viol: Check sliding window (5 frames) & confirmation (>= 3)
        opt Confirmed & outside cooldown (3s)
            Viol->>Store: Save violation record & side-by-side evidence
        end
    end
```

---

## Violation Confirmation State Machine

To avoid false alerts from single-frame motion blur or brief occlusions, `ViolationEngine` requires repeated observations before recording a confirmed `NO_HELMET` event:

```mermaid
stateDiagram-v2
    [*] --> Observing: Rider associated with motorcycle

    Observing --> UNKNOWN: Crop fails sharpness/size check\nor confidence < unknown_threshold (0.40)
    Observing --> HELMET: Helmet confidence >= 0.50
    Observing --> CandidateViolation: No-helmet confidence >= 0.65

    UNKNOWN --> Observing: Next frame
    HELMET --> Observing: Next frame

    state CandidateViolation {
        [*] --> SlidingWindow
        SlidingWindow: Evaluate last 5 frames (helmet_window)
        SlidingWindow: Count NO_HELMET frames
    }

    CandidateViolation --> Observing: < 3 NO_HELMET frames\nin window
    CandidateViolation --> ConfirmedViolation: >= 3 NO_HELMET frames\n(confirmation_frames)

    ConfirmedViolation --> Cooldown: Write SQLite violation\n& side-by-side evidence
    Cooldown --> Observing: After cooldown_seconds (3s)
```

---

## Database Schema

All session metadata, tracked vehicles, rider classifications, confirmed violations, and counting events are stored in SQLite (`database/schema.sql`):

```mermaid
erDiagram
    SESSIONS ||--o{ VEHICLES : records
    SESSIONS ||--o{ RIDERS : records
    SESSIONS ||--o{ VIOLATIONS : logs
    SESSIONS ||--o{ DETECTION_EVENTS : emits

    SESSIONS {
        int id PK
        text session_uuid UK
        text source_type
        text source_name
        text camera_name
        text start_time
        text end_time
        text processing_status
        text selected_device
    }

    VEHICLES {
        int id PK
        int session_id FK
        int tracking_id
        text vehicle_type
        text first_seen
        text last_seen
        real confidence
    }

    RIDERS {
        int id PK
        int session_id FK
        int tracking_id
        int vehicle_tracking_id
        text first_seen
        text last_seen
        text helmet_status
        real helmet_confidence
    }

    VIOLATIONS {
        int id PK
        int session_id FK
        int vehicle_tracking_id
        int rider_tracking_id
        text violation_timestamp
        real confidence
        text evidence_path
        text event_status
    }

    DETECTION_EVENTS {
        int id PK
        int session_id FK
        int frame_number
        text event_type
        int tracking_id
        real confidence
        text created_at
    }
```

---

## Default Thresholds & Parameters

Configured in `config/model_config.yaml` and tunable per session via **Model Configuration** and **System Settings**:

```mermaid
xychart-beta
    title "Default Detection & Classification Thresholds (model_config.yaml)"
    x-axis ["Vehicle Conf", "Unknown Thresh", "NMS IoU", "Helmet Conf", "No-Helmet Conf"]
    y-axis "Score (0.0 - 1.0)" 0 --> 1.0
    bar [0.35, 0.40, 0.50, 0.50, 0.65]
```

| Parameter | Default | Description |
| --- | --- | --- |
| `vehicle_model` | `yolo11n.pt` | Shared detector for vehicles and people |
| `helmet_model` | `weights/helmet_best.pt` | Two-class (`helmet`, `no_helmet`) classifier |
| `head_model` | `weights/head_best.pt` | Optional head detector within upper rider crop |
| `image_size` / `helmet_image_size` | `640` / `256` | Inference input sizes (px) |
| `tracker` / `track_timeout` | `bytetrack.yaml` / `30` | Tracker config and max lost frames |
| `confirmation_frames` / `helmet_window` | `3` / `5` | Minimum `NO_HELMET` hits within sliding window |
| `cooldown_seconds` | `3` | Cooldown between repeated violation logs |
| `evidence_retention_days` | `30` | Automatic pruning age for `data/evidence/` |

---

## Installation

Use **Python 3.10 or 3.11**.

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m streamlit run app.py
```

### Linux

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501).

- **CPU-only PyTorch:** Install `torch` and `torchvision` from the CPU wheel index before `requirements.txt`:
  ```bash
  python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
  ```
- **NVIDIA CUDA:** Use the driver-compatible command from the [PyTorch installer](https://pytorch.org/get-started/locally/) before installing `requirements.txt`. Check **System Settings** in the dashboard to verify CUDA availability and GPU selection.

---

## Dashboard & Counting Modes

The application (`app.py`) exposes 10 pages:

1. **Dashboard Overview** — Session status, hardware info, aggregate counts, compliance rate, and recent confirmed events.
2. **Live Surveillance** — Local webcam index or RTSP URL with **Balanced**, **Faster**, **More detail**, or **Custom** presets and bounded RTSP reconnects.
3. **Video Analysis** — MP4, AVI, MOV, and MKV processing with sampled frame previews, progress tracking, and downloadable H.264 annotated MP4 output.
4. **Image Analysis** — Single-image inspection (JPEG, PNG, WebP) without creating traffic-session database records.
5. **Vehicle Analytics** — Event totals, UTC-aggregated traffic flow, vehicle mix, and line-crossing direction charts.
6. **Helmet Violations** — Confirmed rider records and compliance trends (`HELMET / (HELMET + NO_HELMET)`, excluding `UNKNOWN`).
7. **Evidence Records** — Side-by-side original + annotated frames, protected by `TRAFFIC_EVIDENCE_PASSWORD` in `.env`.
8. **Reports & Exports** — Actual session exports to CSV, Excel (`.xlsx`), and PDF (with embedded charts).
9. **Model Configuration** — Live session overrides for model paths and confidence thresholds.
10. **System Settings** — Processing presets, device selection, and evidence retention controls.

### Counting Modes

Choose a counting mode before starting a video or live source (coordinates normalized `[0, 1]` from top-left):

- **Unique tracks:** Counts each distinct tracked object once per session.
- **Line crossing:** Counts once per track and crossing direction using the signed cross product of the directed line and object position.
- **Zone entry:** Counts each track once upon entering (or appearing inside) a defined polygon.

---

## Models & Training Workflow

```mermaid
flowchart LR
    RAW["Raw Datasets\n(Helmet / Head)"] --> PREP["training/prepare_dataset.py\n(train / val / test split)"]
    PREP --> TR_HELM["training/train_helmet.py\n(helmet, no_helmet)"]
    PREP --> TR_HEAD["training/train_head.py\n(optional head)"]
    TR_HELM & TR_HEAD --> VAL["training/validate_model.py"]
    VAL --> EVAL["training/evaluate_model.py\n(Precision, Recall, F1, mAP)"]
    EVAL --> W["weights/helmet_best.pt\nweights/head_best.pt"]
```

Expected dataset layout (`data.yaml` at dataset root):

```yaml
path: .
train: images/train
val: images/val
test: images/test
names:
  0: helmet
  1: no_helmet
```

Training and evaluation commands:

```bash
python -m training.prepare_dataset --data datasets/helmet_dataset/data.yaml
python -m training.train_helmet --epochs 100 --batch 16 --imgsz 640 --patience 20 --lr 0.001
python -m training.train_head --data datasets/head_dataset/data.yaml
python -m training.validate_model --weights weights/helmet_best.pt
python -m training.evaluate_model --weights weights/helmet_best.pt --split test
```

- Place official `yolo11n.pt`, `yolo11s.pt`, or `yolo11m.pt` in the project root or `weights/` (default `yolo11n.pt` auto-downloads if absent).
- Supply `weights/helmet_best.pt` (and optionally `weights/head_best.pt`). Without `head_best.pt`, the pipeline falls back to upper-rider cropping with minimum size and sharpness checks.

---

## Testing & Deployment

### Running Tests

```bash
python -m pytest -v
```

Integration tests activate when `TRAFFIC_TEST_VEHICLE_WEIGHTS` and `TRAFFIC_TEST_VIDEO` point to local test assets (optionally `TRAFFIC_TEST_HELMET_WEIGHTS`).

### Docker Compose

```bash
docker compose up --build
```

`docker-compose.yml` binds `127.0.0.1:8501:8501` and mounts `./data/database`, `./data/evidence`, `./data/output`, and `./weights`. GPU containers require the NVIDIA Container Toolkit and a CUDA-enabled PyTorch base image.

---

## Project Structure

| Directory | Responsibility |
| --- | --- |
| `config/` | YAML defaults (`model_config.yaml`), validation, and runtime settings (`settings.py`) |
| `models/` | YOLO11 vehicle/person detection, ByteTrack wrapper, head cropping, and helmet classification |
| `core/` | Device selection, capture, `Pipeline`, rider association, counting, and violation confirmation |
| `database/` | SQLite schema (`schema.sql`), transactions, and session queries (`db_manager.py`) |
| `dashboard/` | Streamlit pages, Plotly visualizations, and evidence review tools |
| `training/` | Dataset preparation, Kaggle/EdgeVision helpers, training, validation, and evaluation |
| `utils/` | Image/video helpers, validators, annotation drawing, exports, and logging |
| `tests/` | Unit tests and opt-in integration tests |

---

## Known Limitations

- Track IDs are session-scoped and may reset after extended occlusion.
- Geometry-based rider association and cooldowns can be ambiguous in dense, overlapping traffic.
- Camera perspective, motion blur, lighting, and `frame_skip` directly impact classification accuracy; low-quality crops default to `UNKNOWN`.
- Annotated MP4 exports contain video frames without source audio.
- Set a strong `TRAFFIC_EVIDENCE_PASSWORD` in `.env` and restrict OS/network access before exposing any deployment beyond loopback.
