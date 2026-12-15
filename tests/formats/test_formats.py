"""Each format writes the synthetic objects and reads back the fields that it keeps."""

from pathlib import Path
from typing import Any

import numpy as np
import pytest
from pycocotools import mask as coco_mask

from implementation.formats import cityscapes, coco, voc, yolo
from implementation.formats.detections import Detections

CLASSES = ("person", "dog")
SIZES = {"a.jpg": (20, 10), "b.jpg": (16, 16)}


def _rle(height: int, width: int, filled: bool) -> dict[str, Any]:
    mask = np.zeros((height, width), dtype=np.uint8)
    if filled:
        mask[2:6, 3:9] = 1
    encoded = coco_mask.encode(np.asfortranarray(mask))
    return {"size": list(encoded["size"]), "counts": encoded["counts"].decode("utf-8")}


def _row(image_file: str, label: str, box: list[float], filled: bool = True) -> dict[str, Any]:
    width, height = SIZES[image_file]
    return {
        "object_id": f"{image_file}-{label}",
        "class_label": label,
        "bbox_coordinates": box,
        "segmentation_mask": _rle(height, width, filled),
        "detection_confidence": 0.75,
        "image_file": image_file,
        "image_size": [width, height],
    }


@pytest.fixture
def detections() -> Detections:
    rows = [
        _row("a.jpg", "person", [1.4, 2.6, 5.0, 3.0]),
        _row("a.jpg", "cat", [0.0, 0.0, 2.0, 2.0]),
        _row("b.jpg", "dog", [4.0, 4.0, 8.0, 6.0], filled=False),
    ]
    return Detections(rows, SIZES)


def test_coco_keeps_five_fields_and_an_integer_id(detections: Detections, tmp_path: Path) -> None:
    coco.write(detections, tmp_path, classes=CLASSES)
    records = coco.read(tmp_path, detections)
    assert records[0]["object_id"] == 1
    assert records[0]["bbox_coordinates"] == [1.4, 2.6, 5.0, 3.0]
    assert records[0]["segmentation_mask"] == detections.rows[0]["segmentation_mask"]
    assert records[0]["detection_confidence"] == 0.75
    assert records[1]["class_label"] is None


def test_voc_rounds_the_box_to_integer_pixels(detections: Detections, tmp_path: Path) -> None:
    voc.write(detections, tmp_path)
    records = voc.read(tmp_path, detections)
    assert records[0] == {"class_label": "person", "bbox_coordinates": [1.0, 3.0, 5.0, 3.0]}


def test_yolo_drops_an_unknown_class_and_writes_lf(detections: Detections, tmp_path: Path) -> None:
    yolo.write(detections, tmp_path, classes=CLASSES)
    assert (tmp_path / "a.txt").read_bytes() == b"0 0.195000 0.410000 0.250000 0.300000\n"
    records = yolo.read(tmp_path, detections)
    assert records[0]["class_label"] == "person"
    assert records[1] == {}
    assert records[2]["class_label"] == "dog"


def test_cityscapes_keeps_a_polygon_and_marks_an_empty_mask(
    detections: Detections, tmp_path: Path
) -> None:
    cityscapes.write(detections, tmp_path, simplify_px=1.0)
    records = cityscapes.read(tmp_path, detections)
    assert sorted(map(tuple, records[0]["segmentation_mask"]["polygon"])) == [
        (3.0, 2.0),
        (3.0, 5.0),
        (8.0, 2.0),
        (8.0, 5.0),
    ]
    assert records[2]["segmentation_mask"]["polygon"] == [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]]
