"""COCO: one instances.json with the images, the categories and the annotations.

The writer keeps object_id (`id`), class_label (`category_id` and the name of
its category), bbox_coordinates (`bbox`), segmentation_mask (`segmentation`, an
RLE) and detection_confidence (`score`, from the results format). It drops the
other fields. The reader pairs annotation `id` k + 1 with the object k.
"""

import json
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from implementation.formats.detections import Detections, Record, Row

FILE_NAME = "instances.json"
UNKNOWN_CATEGORY_ID = 0
"""The category id of a class that is not in the list of classes."""


def write(detections: Detections, folder: Path, *, classes: Sequence[str]) -> None:
    """Write the objects to folder/instances.json."""
    image_ids = _number_images(detections.rows)
    categories = [
        {"id": index + 1, "name": name, "supercategory": "object"}
        for index, name in enumerate(classes)
    ]
    category_ids = {name: index + 1 for index, name in enumerate(classes)}
    payload = {
        "images": [
            _image(name, number, detections.image_sizes) for name, number in image_ids.items()
        ],
        "categories": categories,
        "annotations": [
            _annotation(annotation_id, row, (image_ids[row["image_file"]], category_ids))
            for annotation_id, row in enumerate(detections.rows, start=1)
        ],
    }
    folder.mkdir(parents=True, exist_ok=True)
    (folder / FILE_NAME).write_text(json.dumps(payload), encoding="utf-8")


def _number_images(rows: Sequence[Row]) -> dict[str, int]:
    image_ids: dict[str, int] = {}
    for row in rows:
        image_ids.setdefault(row["image_file"], len(image_ids) + 1)
    return image_ids


def _image(name: str, image_id: int, image_sizes: Mapping[str, tuple[int, int]]) -> dict[str, Any]:
    width, height = image_sizes[name]
    return {"id": image_id, "file_name": name, "width": width, "height": height}


def _annotation(
    annotation_id: int, row: Row, image_and_categories: tuple[int, Mapping[str, int]]
) -> dict[str, Any]:
    image_id, category_ids = image_and_categories
    x, y, width, height = row["bbox_coordinates"]
    return {
        "id": annotation_id,
        "image_id": image_id,
        "category_id": category_ids.get(row["class_label"], UNKNOWN_CATEGORY_ID),
        "bbox": [float(x), float(y), float(width), float(height)],
        "area": float(width * height),
        "iscrowd": 0,
        "segmentation": row["segmentation_mask"],
        "score": float(row["detection_confidence"]),
    }


def read(folder: Path, detections: Detections) -> list[Record]:
    """Read folder/instances.json back: one record for each object."""
    payload = json.loads((folder / FILE_NAME).read_text(encoding="utf-8"))
    names = {category["id"]: category["name"] for category in payload["categories"]}
    annotations = {annotation["id"]: annotation for annotation in payload["annotations"]}
    positions = range(len(detections.rows))
    return [_record(annotations.get(position + 1), names) for position in positions]


def _record(annotation: Mapping[str, Any] | None, names: Mapping[int, str]) -> Record:
    if annotation is None:
        return {}
    return {
        "object_id": annotation["id"],
        "class_label": names.get(annotation["category_id"]),
        "bbox_coordinates": list(annotation["bbox"]),
        "segmentation_mask": annotation["segmentation"],
        "detection_confidence": annotation.get("score"),
    }
