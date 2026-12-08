"""Combine Kaggle and EdgeVision training crops while keeping held-out splits."""

import argparse
from pathlib import Path
import shutil

import yaml


def combine(kaggle: Path, edge: Path, output: Path):
    if output.exists():
        raise FileExistsError(output)
    for source, prefix in ((kaggle, "kaggle"), (edge, "edge")):
        for split in ("train", "val", "test"):
            if prefix == "edge" and split == "val":
                continue
            for image in (source / "images" / split).glob("*.jpg"):
                label = source / "labels" / split / f"{image.stem}.txt"
                if not label.is_file():
                    raise ValueError(f"Missing label {label}")
                destination = output / "images" / split
                destination.mkdir(parents=True, exist_ok=True)
                (output / "labels" / split).mkdir(parents=True, exist_ok=True)
                shutil.copy2(image, destination / f"{prefix}_{image.name}")
                shutil.copy2(label, output / "labels" / split / f"{prefix}_{image.stem}.txt")
    config = {"path": ".", "train": "images/train", "val": "images/val",
              "test": "images/test", "names": ["helmet", "no_helmet"]}
    (output / "data.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    for split in ("train", "val", "test"):
        print(split, len(list((output / "images" / split).glob("*.jpg"))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kaggle", type=Path, default=Path("datasets/helmet_dataset"))
    parser.add_argument("--edge", type=Path, default=Path("datasets/edgevision_helmet"))
    parser.add_argument("--output", type=Path, default=Path("datasets/combined_helmet"))
    args = parser.parse_args()
    combine(args.kaggle, args.edge, args.output)


if __name__ == "__main__":
    main()
