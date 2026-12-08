"""Prepare EdgeVision head crops using the existing helmet label order."""

import argparse
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random

from PIL import Image
import yaml

from training.prepare_kaggle_helmet import context_box, crop_labels


def prepare(source: Path, output: Path, kaggle: Path, seed: int = 42):
    images = source / "images"
    labels = source / "labels" / "yolo"
    files = sorted(images.glob("*.jpg"))
    if not files or any(not (labels / f"{image.stem}.txt").is_file() for image in files):
        raise ValueError("EdgeVision images and YOLO labels must match.")
    if output.exists():
        raise FileExistsError(output)

    known = {sha256(path.read_bytes()).digest() for path in
             (kaggle / "images").rglob("*.jpg")}
    seen = set(known)
    samples = []
    for image in files:
        digest = sha256(image.read_bytes()).digest()
        if digest not in seen:
            samples.append(image)
            seen.add(digest)
    Random(seed).shuffle(samples)
    counts = Counter()
    invalid = []
    for index, image_path in enumerate(samples):
        # Reserve the original Kaggle test set and keep all EdgeVision test
        # images out of training and validation.
        split = "train" if index < .9 * len(samples) else "test"
        with Image.open(image_path) as original:
            image = original.convert("RGB")
        width, height = image.size
        boxes = []
        for line in (labels / f"{image_path.stem}.txt").read_text(encoding="utf-8").splitlines():
            values = line.split()
            if len(values) != 5:
                raise ValueError(f"Malformed label in {image_path.stem}")
            cls = int(values[0])
            if cls not in (0, 1, 2):
                raise ValueError(f"Unexpected class {cls}")
            x, y, w, h = map(float, values[1:])
            if (min(x, y) < 0 or max(x, y) > 1 or min(w, h) <= 0
                    or x - w / 2 < 0 or x + w / 2 > 1
                    or y - h / 2 < 0 or y + h / 2 > 1):
                if cls == 0:
                    continue
                invalid.append(image_path.name)
                boxes = []
                break
            if cls == 0:
                continue
            boxes.append((0 if cls == 2 else 1, (x - w / 2) * width,
                          (y - h / 2) * height, (x + w / 2) * width,
                          (y + h / 2) * height))
        if image_path.name in invalid:
            continue
        image_dir = output / "images" / split
        label_dir = output / "labels" / split
        image_dir.mkdir(parents=True, exist_ok=True)
        label_dir.mkdir(parents=True, exist_ok=True)
        counts[f"{split}_images"] += 1
        for number, box in enumerate(boxes):
            window = context_box(box, width, height)
            if min(window[2] - window[0], window[3] - window[1]) < 18:
                continue
            crop = image.crop(window)
            if min(crop.size) < 18:
                continue
            name = f"edge_{image_path.stem}_{number:02d}"
            crop.save(image_dir / f"{name}.jpg", quality=92)
            rows = list(crop_labels(boxes, window))
            (label_dir / f"{name}.txt").write_text(
                "\n".join(f"{cls} " + " ".join(f"{value:.8f}" for value in coords)
                          for cls, *coords in rows) + "\n", encoding="utf-8")
            counts[f"{split}_crops"] += 1
            counts["helmet" if box[0] == 0 else "no_helmet"] += 1

    config = {"path": ".", "train": "images/train", "val": "images/test",
              "test": "images/test", "names": ["helmet", "no_helmet"]}
    (output / "data.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    print(dict(counts))
    print(f"Excluded {len(invalid)} images with invalid helmet boxes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--kaggle", type=Path, default=Path("datasets/helmet_dataset"))
    args = parser.parse_args()
    prepare(args.source, args.output, args.kaggle)


if __name__ == "__main__":
    main()
