import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from core.device_manager import select_device
from models.vehicle_detector import COCO_MODELS
from training.prepare_dataset import validate_dataset


def train(classes, default_data):
    parser = argparse.ArgumentParser(description="Train a YOLO11 traffic detection model.")
    parser.add_argument("--data", default=default_data)
    parser.add_argument("--weights", default="yolo11n.pt")
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--patience", type=int, default=20)
    parser.add_argument("--lr", type=float, default=.01)
    parser.add_argument("--project", default="runs/traffic")
    parser.add_argument("--name", default=classes[0])
    args = parser.parse_args()
    config, summary = validate_dataset(args.data, classes)
    if args.weights not in COCO_MODELS and not Path(args.weights).is_file():
        parser.error("Supply local pretrained weights or an official YOLO11 n/s/m model.")
    from ultralytics import YOLO

    print(f"Validated splits: {summary}")
    with TemporaryDirectory() as directory:
        path = Path(directory) / "data.yaml"
        path.write_text(yaml.safe_dump(config), encoding="utf-8")
        detector = YOLO(args.weights)
        detector.train(data=str(path), device=select_device(args.device).selected,
                       epochs=args.epochs, batch=args.batch, imgsz=args.imgsz,
                       patience=args.patience, lr0=args.lr, optimizer="AdamW",
                       project=args.project, name=args.name, plots=True, save=True)
        best = Path(detector.trainer.best)
        if not best.is_file():
            raise RuntimeError("Training finished without a best checkpoint.")
        print(f"Best checkpoint: {best}")


if __name__ == "__main__":
    train(["helmet", "no_helmet"], "datasets/helmet_dataset/data.yaml")
