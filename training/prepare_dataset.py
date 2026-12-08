import argparse
from pathlib import Path

from PIL import Image
import yaml

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def validate_dataset(data_path, classes):
    data_path = Path(data_path).resolve()
    config = yaml.safe_load(data_path.read_text(encoding="utf-8"))
    if not isinstance(config, dict):
        raise ValueError("Dataset YAML must contain a mapping.")
    names = config.get("names")
    if isinstance(names, dict):
        names = [names.get(i) for i in range(len(names))]
    if names != classes or config.get("nc", len(classes)) != len(classes):
        raise ValueError(f"Expected class mapping: {classes}")
    root = (data_path.parent / config.get("path", ".")).resolve()
    summary, directories = {}, set()
    for split in ("train", "val", "test"):
        if split not in config and split == "test":
            continue
        if not isinstance(config.get(split), str):
            raise ValueError(f"Missing or invalid {split} split.")
        images = (root / config[split]).resolve()
        try:
            relative = images.relative_to(root / "images")
        except ValueError:
            raise ValueError(f"Place {split} under the dataset images directory.") from None
        if any(images.is_relative_to(other) or other.is_relative_to(images) for other in directories):
            raise ValueError("Dataset splits overlap.")
        directories.add(images)
        labels = root / "labels" / relative
        files = [path for path in images.rglob("*") if path.suffix.lower() in EXTENSIONS and path.is_file()]
        if not files:
            raise ValueError(f"No images found in {split}.")
        positive = 0
        for image in files:
            with Image.open(image) as source:
                source.verify()
            label = (labels / image.relative_to(images)).with_suffix(".txt")
            if not label.is_file():
                raise ValueError(f"Missing label {label}. Use an empty file for negative images.")
            for number, line in enumerate(label.read_text(encoding="utf-8").splitlines(), 1):
                try:
                    cls, x, y, w, h = line.split()
                    x, y, w, h = map(float, (x, y, w, h))
                    if not (0 <= int(cls) < len(classes) and 0 < w <= 1 and 0 < h <= 1 and
                            -.00001 <= x - w / 2 <= x + w / 2 <= 1.00001 and
                            -.00001 <= y - h / 2 <= y + h / 2 <= 1.00001):
                        raise ValueError
                except ValueError:
                    raise ValueError(f"Invalid YOLO label at {label}:{number}") from None
                positive += 1
        if positive == 0:
            raise ValueError(f"The {split} split needs at least one labeled object.")
        summary[split] = len(files)
        config[split] = str(images)
    config["path"] = str(root)
    return config, summary


def main():
    parser = argparse.ArgumentParser(description="Validate a YOLO detection dataset.")
    parser.add_argument("--data", required=True)
    parser.add_argument("--kind", choices=["helmet", "head"], default="helmet")
    args = parser.parse_args()
    _, summary = validate_dataset(args.data, ["head"] if args.kind == "head" else ["helmet", "no_helmet"])
    print(summary)


if __name__ == "__main__":
    main()
