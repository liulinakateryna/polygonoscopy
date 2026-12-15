"""Fidelity: what a format loses in value on the fields that it keeps.

For each object and format: the IoU and the mean absolute coordinate error of
the box, the absolute error of the detection confidence (COCO only) and the IoU
of the mask (COCO through its RLE, Cityscapes through its polygon). A value
that cannot be measured stays NaN, and the CSV writes it as an empty cell.
"""

from collections.abc import Mapping, Sequence
from typing import Any, NamedTuple

import numpy as np
import numpy.typing as npt
import pandas as pd

from implementation.common.stats import describe
from implementation.formats.detections import Record, Row
from implementation.masks.polygon import MIN_VERTICES, polygon_to_mask
from implementation.masks.rle import rle_to_mask

METRICS = ("bbox_iou", "bbox_l1_px", "conf_abs_err", "mask_iou")

Mask = npt.NDArray[np.bool_]


class Original(NamedTuple):
    """The values that the pipeline recorded for an object, as fidelity compares them."""

    position: int
    bbox: Any
    confidence: Any
    mask: Mask | None
    height_width: tuple[int, int]


def fidelity_table(
    rows: Sequence[Row], records_by_format: Mapping[str, Sequence[Record]]
) -> pd.DataFrame:
    """Return one row for each object and format: the object position, the format, the metrics."""
    table: list[dict[str, Any]] = []
    for position, row in enumerate(rows):
        original = _original(position, row)
        table.extend(
            _measure(original, format_name, records[position])
            for format_name, records in records_by_format.items()
        )
    return pd.DataFrame(table)


def _original(position: int, row: Row) -> Original:
    segmentation = row.get("segmentation_mask")
    image_size = row.get("image_size")
    height, width = image_size[::-1] if image_size else (0, 0)
    mask = rle_to_mask(segmentation) if segmentation else None
    return Original(
        position,
        row.get("bbox_coordinates"),
        row.get("detection_confidence"),
        mask,
        (height, width),
    )


def _measure(original: Original, format_name: str, record: Record) -> dict[str, Any]:
    measured: dict[str, Any] = {"object_idx": original.position, "format": format_name}
    measured.update(dict.fromkeys(METRICS, np.nan))
    measured.update(_box_errors(original.bbox, record.get("bbox_coordinates")))
    if format_name == "coco":
        measured.update(_confidence_error(original.confidence, record.get("detection_confidence")))
    measured.update(_mask_error(original, format_name, record))
    return measured


def _box_errors(original: Any, read_back: Any) -> dict[str, float]:
    if not (original and read_back):
        return {}
    return {
        "bbox_iou": bbox_iou(original, read_back),
        "bbox_l1_px": bbox_l1_px(original, read_back),
    }


def _confidence_error(original: Any, read_back: Any) -> dict[str, float]:
    if original is None or read_back is None:
        return {}
    return {"conf_abs_err": abs(float(original) - float(read_back))}


def _mask_error(original: Original, format_name: str, record: Record) -> dict[str, float]:
    if original.mask is None:
        return {}
    read_back = _read_back_mask(format_name, record.get("segmentation_mask"), original.height_width)
    if read_back is None:
        return {}
    return {"mask_iou": mask_iou(original.mask, read_back)}


def _read_back_mask(
    format_name: str, segmentation: Any, height_width: tuple[int, int]
) -> Mask | None:
    if not segmentation:
        return None
    if format_name == "coco":
        return rle_to_mask(segmentation)
    if format_name == "cityscapes" and min(height_width) > 0:
        return _polygon_mask(segmentation, height_width)
    return None


def _polygon_mask(segmentation: Any, height_width: tuple[int, int]) -> Mask | None:
    polygon = segmentation.get("polygon")
    if not polygon or len(polygon) < MIN_VERTICES:
        return None
    return polygon_to_mask(polygon, *height_width)


def bbox_iou(first: Sequence[float], second: Sequence[float]) -> float:
    """IoU of two [x, y, w, h] boxes; 0 when the union is not positive."""
    first_x, first_y, first_width, first_height = first
    second_x, second_y, second_width, second_height = second
    overlap_width = max(
        0.0, min(first_x + first_width, second_x + second_width) - max(first_x, second_x)
    )
    overlap_height = max(
        0.0, min(first_y + first_height, second_y + second_height) - max(first_y, second_y)
    )
    intersection = overlap_width * overlap_height
    union = first_width * first_height + second_width * second_height - intersection
    if union <= 0:
        return 0.0
    return intersection / union


def bbox_l1_px(first: Sequence[float], second: Sequence[float]) -> float:
    """Mean absolute difference of the four box coordinates, in pixels."""
    return float(np.mean(np.abs(np.asarray(first) - np.asarray(second))))


def mask_iou(first: Mask, second: Mask) -> float:
    """IoU of two binary masks; 0 when the union is empty."""
    intersection = np.logical_and(first, second).sum()
    union = np.logical_or(first, second).sum()
    if union == 0:
        return 0.0
    return float(intersection / union)


def fidelity_summary(table: pd.DataFrame, formats: Sequence[str]) -> pd.DataFrame:
    """Return n, mean, std, min, p50, p95 and max of each metric that a format has values for."""
    summary: list[dict[str, Any]] = []
    for format_name in formats:
        summary.extend(_summary_of_format(table[table["format"] == format_name], format_name))
    return pd.DataFrame(summary)


def _summary_of_format(of_format: pd.DataFrame, format_name: str) -> list[dict[str, Any]]:
    summary: list[dict[str, Any]] = []
    for metric in METRICS:
        values = of_format[metric].dropna().to_numpy()
        if values.size:
            summary.append({"format": format_name, "metric": metric, **describe(values)})
    return summary
