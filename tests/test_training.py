from PIL import Image
import pytest

from training.prepare_dataset import validate_dataset


def test_yolo_dataset_validation(tmp_path):
    for split in ("train", "val", "test"):
        images = tmp_path / "images" / split
        labels = tmp_path / "labels" / split
        images.mkdir(parents=True)
        labels.mkdir(parents=True)
        Image.new("RGB", (24, 24)).save(images / "sample.png")
        (labels / "sample.txt").write_text("0 .5 .5 .4 .4\n", encoding="utf-8")
    yaml = tmp_path / "data.yaml"
    yaml.write_text("path: .\ntrain: images/train\nval: images/val\ntest: images/test\nnames: [helmet, no_helmet]\n",
                    encoding="utf-8")
    _, summary = validate_dataset(yaml, ["helmet", "no_helmet"])
    assert summary == {"train": 1, "val": 1, "test": 1}
    (tmp_path / "labels/train/sample.txt").write_text("2 .5 .5 .4 .4\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid YOLO label"):
        validate_dataset(yaml, ["helmet", "no_helmet"])
