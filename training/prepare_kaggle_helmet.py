"""Convert the Kaggle Bikes Helmets VOC archive to head-crop YOLO data."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from pathlib import Path, PurePosixPath
from random import Random
from xml.etree import ElementTree
from zipfile import ZipFile

from PIL import Image
import yaml

CLASSES = {"with_helmet": 0, "without_helmet": 1}


def read_boxes(archive, member, width, height):
    boxes = []
    root = ElementTree.fromstring(archive.read(member))
    for obj in root.findall("object"):
        name = "_".join(obj.findtext("name", "").strip().lower().replace("-", " ").split())
        if name not in CLASSES:
            raise ValueError(f"Unexpected class {name!r} in {member}")
        box = obj.find("bndbox")
        x1, y1, x2, y2 = (float(box.findtext(key)) for key in ("xmin", "ymin", "xmax", "ymax"))
        x1, y1, x2, y2 = max(0, x1), max(0, y1), min(width, x2), min(height, y2)
        if x2 <= x1 or y2 <= y1:
            return None
        boxes.append((CLASSES[name], x1, y1, x2, y2))
    return boxes


def context_box(box, width, height):
    _, x1, y1, x2, y2 = box
    # Retain the contextual margin that surrounds a head in an upper-rider crop.
    pad_x, pad_y = .45 * (x2 - x1), .45 * (y2 - y1)
    return (max(0, int(x1 - pad_x)), max(0, int(y1 - pad_y)),
            min(width, int(x2 + pad_x + 1)), min(height, int(y2 + 1.4 * pad_y + 1)))


def crop_labels(boxes, window):
    left, top, right, bottom = window
    width, height = right - left, bottom - top
    for label, x1, y1, x2, y2 in boxes:
        a, b, c, d = max(x1, left), max(y1, top), min(x2, right), min(y2, bottom)
        if c <= a or d <= b:
            continue
        if (c - a) * (d - b) < .75 * (x2 - x1) * (y2 - y1):
            continue
        yield (label, ((a + c) / 2 - left) / width, ((b + d) / 2 - top) / height,
               (c - a) / width, (d - b) / height)


def prepare(archive_path, output, seed):
    with ZipFile(archive_path) as archive:
        members = [PurePosixPath(name) for name in archive.namelist()]
        images = {p.stem: str(p) for p in members if p.suffix.lower() in {".jpg", ".jpeg", ".png"}}
        annotations = {p.stem: str(p) for p in members if p.suffix.lower() == ".xml"}
        if not annotations or annotations.keys() - images.keys():
            raise ValueError("The archive must contain matching images and VOC annotations.")
        groups = defaultdict(list)
        for stem in sorted(annotations):
            digest = sha256(archive.read(images[stem])).digest()
            groups[digest].append(stem)
        samples = list(groups.values())
        Random(seed).shuffle(samples)
        output.mkdir(parents=True, exist_ok=False)
        counts = defaultdict(Counter)
        skipped = []
        for index, group in enumerate(samples):
            split = "train" if index < .8 * len(samples) else "val" if index < .9 * len(samples) else "test"
            image_dir, label_dir = output / "images" / split, output / "labels" / split
            image_dir.mkdir(parents=True, exist_ok=True)
            label_dir.mkdir(parents=True, exist_ok=True)
            stem = group[0]
            with Image.open(BytesIO(archive.read(images[stem]))) as source:
                image = source.convert("RGB")
            boxes = read_boxes(archive, annotations[stem], *image.size)
            if boxes is None:
                skipped.append(annotations[stem])
                continue
            counts[split]["source_images"] += 1
            for number, box in enumerate(boxes):
                window = context_box(box, *image.size)
                labels = list(crop_labels(boxes, window))
                name = f"{index:04d}_{number:02d}"
                image.crop(window).save(image_dir / f"{name}.jpg", quality=92)
                lines = [f"{key} " + " ".join(f"{value:.8f}" for value in values)
                         for key, *values in labels]
                (label_dir / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
                counts[split]["crops"] += 1
                counts[split].update("helmet" if key == 0 else "no_helmet" for key, *_ in labels)
        config = {"path": ".", "train": "images/train", "val": "images/val",
                  "test": "images/test", "names": ["helmet", "no_helmet"]}
        (output / "data.yaml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
        print(f"{len(annotations)} source annotations, {len(samples)} unique image files")
        if skipped:
            print(f"Excluded {len(skipped)} images with invalid boxes: {sorted(skipped)}")
        for split, stats in counts.items():
            print(f"{split}: {dict(stats)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    prepare(args.archive, args.output, args.seed)


if __name__ == "__main__":
    main()
