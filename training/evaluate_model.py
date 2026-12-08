import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from core.device_manager import select_device
from training.prepare_dataset import validate_dataset


def main(default_split="test"):
    parser = argparse.ArgumentParser(description="Evaluate trained weights against a labeled YOLO split.")
    parser.add_argument("--weights", default="weights/helmet_best.pt")
    parser.add_argument("--data", default="datasets/helmet_dataset/data.yaml")
    parser.add_argument("--kind", choices=["helmet", "head"], default="helmet")
    parser.add_argument("--split", choices=["val", "test"], default=default_split)
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--imgsz", type=int, default=640)
    args = parser.parse_args()
    classes = ["head"] if args.kind == "head" else ["helmet", "no_helmet"]
    config, summary = validate_dataset(args.data, classes)
    if args.split not in summary or not Path(args.weights).is_file():
        parser.error("The requested dataset split and local trained weights are required.")
    from ultralytics import YOLO

    detector = YOLO(args.weights)
    if detector.task != "detect" or list(detector.names.values()) != classes:
        parser.error("Model task or class mapping does not match the dataset.")
    result_paths = []
    detector.add_callback("on_val_end", lambda validator: result_paths.append(validator.save_dir))
    with TemporaryDirectory() as directory:
        path = Path(directory) / "data.yaml"
        path.write_text(yaml.safe_dump(config), encoding="utf-8")
        metrics = detector.val(data=str(path), split=args.split, plots=True,
                               imgsz=args.imgsz, device=select_device(args.device).selected,
                               project="runs/evaluation")
    box = metrics.box
    by_class = {classes[int(cls)]: {"precision": float(box.p[i]), "recall": float(box.r[i]),
                                    "f1": float(box.f1[i]), "mAP50": float(box.ap50[i]),
                                    "mAP50-95": float(box.ap[i])}
                for i, cls in enumerate(box.ap_class_index)}
    print(json.dumps({"precision": float(box.mp), "recall": float(box.mr),
                      "mean_f1": float(box.f1.mean()) if len(box.f1) else 0.0,
                      "mAP50": float(box.map50), "mAP50-95": float(box.map),
                      "by_class": by_class, "plots": str(result_paths[-1]) if result_paths else None}, indent=2))


if __name__ == "__main__":
    main()
