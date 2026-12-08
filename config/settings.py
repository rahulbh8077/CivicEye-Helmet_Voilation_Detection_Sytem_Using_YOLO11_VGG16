from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    vehicle_model: str = "yolo11n.pt"
    helmet_model: str = "weights/helmet_best.pt"
    head_model: str = "weights/head_best.pt"
    device: str = "auto"
    vehicle_confidence: float = .35
    iou: float = .5
    helmet_confidence: float = .5
    no_helmet_confidence: float = .65
    unknown_threshold: float = .4
    image_size: int = 640
    helmet_image_size: int = 256
    frame_skip: int = 1
    tracker: str = "bytetrack.yaml"
    track_timeout: int = 30
    confirmation_frames: int = 3
    helmet_window: int = 5
    cooldown_seconds: float = 3
    evidence_enabled: bool = True
    evidence_retention_days: int = 30
    database_path: str = "data/database/traffic_ai.db"

    def __post_init__(self):
        if self.device not in {"auto", "cpu", "cuda"}:
            raise ValueError("Device must be auto, cpu or cuda.")
        if any(not 0 < v <= 1 for v in (self.vehicle_confidence, self.iou,
                self.helmet_confidence, self.no_helmet_confidence, self.unknown_threshold)):
            raise ValueError("Invalid confidence or IoU threshold.")
        if not 2 <= self.confirmation_frames <= self.helmet_window:
            raise ValueError("Invalid confirmation window.")
        if min(self.frame_skip, self.track_timeout, self.evidence_retention_days) < 1:
            raise ValueError("Intervals and retention must be positive.")
        if (any(size < 32 or size % 32 for size in (self.image_size, self.helmet_image_size))
                or self.cooldown_seconds < 0):
            raise ValueError("Invalid image size or cooldown.")

    @classmethod
    def load(cls, path=ROOT / "config/model_config.yaml"):
        return cls(**(yaml.safe_load(path.read_text(encoding="utf-8")) or {}))
