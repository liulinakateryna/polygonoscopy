"""Cityscapes polygons: one `<image stem>_polygons.json` for each image (gtFine shape).

The writer keeps class_label (`label`) and segmentation_mask as one polygon:
the largest outer contour of the mask, simplified (implementation.masks.polygon).
An empty mask gets three vertices at the origin, so that the file stays
well-formed. The reader pairs object k of an image with the object k of that
image, and returns the polygon in place of the mask.
"""

import json
from pathlib import Path

from implementation.formats.detections import (
    Detections,
    Record,
    Row,
    group_by_image,
    positions_by_image,
)
from implementation.masks.polygon import Polygon, mask_to_polygon
from implementation.masks.rle import rle_to_mask

SUFFIX = "_polygons.json"


def write(detections: Detections, folder: Path, *, simplify_px: float) -> None:
    """Write the objects of each image to folder/<image stem>_polygons.json."""
    folder.mkdir(parents=True, exist_ok=True)
    for image_file, rows in group_by_image(detections.rows).items():
        width, height = rows[0]["image_size"]
        objects = [
            {"label": row["class_label"], "polygon": _polygon(row, simplify_px)} for row in rows
        ]
        payload = {"imgHeight": int(height), "imgWidth": int(width), "objects": objects}
        (folder / f"{Path(image_file).stem}{SUFFIX}").write_text(
            json.dumps(payload), encoding="utf-8"
        )


def _polygon(row: Row, simplify_px: float) -> Polygon:
    polygon = mask_to_polygon(rle_to_mask(row["segmentation_mask"]), simplify_px)
    return polygon or [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]]


def read(folder: Path, detections: Detections) -> list[Record]:
    """Read the JSON files back: one record for each object."""
    records: list[Record] = [{} for _ in detections.rows]
    for image_file, positions in positions_by_image(detections.rows).items():
        path = folder / f"{Path(image_file).stem}{SUFFIX}"
        if not path.exists():
            continue
        objects = json.loads(path.read_text(encoding="utf-8")).get("objects", [])
        for position, element in zip(positions, objects, strict=False):
            records[position] = {
                "class_label": element.get("label"),
                "segmentation_mask": {"polygon": element.get("polygon")},
            }
    return records
