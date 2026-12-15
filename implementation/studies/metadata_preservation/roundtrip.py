"""Round-trip preservation: does a field keep its value after a write and a read?

A value that a reader did not return is lost. Strings must be equal: an integer
id does not preserve a string id. Numbers and box coordinates must agree within
their tolerances. A COCO mask must keep its RLE exactly. A Cityscapes mask must
read back the polygon that the writer derives from the mask, vertex by vertex.
"""

import math
from collections.abc import Mapping, Sequence
from typing import Any, NamedTuple

from implementation.formats.detections import Record, Row
from implementation.masks.polygon import mask_to_polygon
from implementation.masks.rle import rle_to_mask
from implementation.studies.metadata_preservation.parameters import Tolerances

STRING_FIELDS = frozenset(
    {
        "object_id",
        "class_label",
        "text_prompt",
        "detector_model_id",
        "detector_version",
        "segmenter_model_id",
        "timestamp",
        "verification_status",
    }
)
CONFIDENCE_FIELDS = frozenset({"detection_confidence", "mask_confidence"})
BOX_LENGTH = 4
THRESHOLD_MARGIN = 1e-9
"""A rate passes when it reaches the threshold less this margin, against float error."""


class Comparison(NamedTuple):
    """What a round-trip compares: the format, its fields and the tolerances."""

    format_name: str
    fields: tuple[str, ...]
    tolerances: Tolerances


def rates_of_format(
    rows: Sequence[Row], records: Sequence[Record], comparison: Comparison
) -> dict[str, float]:
    """Return, for each field, the fraction of the objects whose value the format preserved."""
    pairs = list(zip(rows, records, strict=True))
    return {field: _rate(field, pairs, comparison) for field in comparison.fields}


def _rate(field: str, pairs: Sequence[tuple[Row, Record]], comparison: Comparison) -> float:
    preserved = sum(
        1
        for row, record in pairs
        if is_preserved(field, (row.get(field), record.get(field)), comparison)
    )
    return preserved / len(pairs) if pairs else 0.0


def passes(rate: float, threshold: float) -> bool:
    """Return whether a preservation rate reaches the per-field threshold."""
    return rate >= threshold - THRESHOLD_MARGIN


def is_preserved(field: str, values: tuple[Any, Any], comparison: Comparison) -> bool:
    """Return whether the value read back (second) preserves the value written (first)."""
    written, read_back = values
    tolerances = comparison.tolerances
    if read_back is None:
        return False
    if field in STRING_FIELDS:
        return isinstance(written, str) and isinstance(read_back, str) and written == read_back
    if field == "bbox_coordinates":
        return _are_close_boxes(written, read_back, tolerances.bbox_pixel_tolerance)
    if field == "segmentation_mask":
        return _is_mask_preserved(comparison.format_name, values, tolerances)
    if field in CONFIDENCE_FIELDS:
        return _are_close_numbers(written, read_back, tolerances.float_tolerance)
    return False


def _are_close_numbers(written: Any, read_back: Any, tolerance: float) -> bool:
    if written is None:
        return False
    try:
        return math.isclose(float(written), float(read_back), abs_tol=tolerance)
    except (TypeError, ValueError):
        return False


def _are_close_boxes(written: Any, read_back: Any, tolerance: float) -> bool:
    if not _are_boxes(written, read_back):
        return False
    return all(
        math.isclose(float(first), float(second), abs_tol=tolerance)
        for first, second in zip(written, read_back, strict=True)
    )


def _are_boxes(written: Any, read_back: Any) -> bool:
    are_lists = isinstance(written, list) and isinstance(read_back, list)
    return are_lists and len(written) == BOX_LENGTH == len(read_back)


def _is_mask_preserved(format_name: str, values: tuple[Any, Any], tolerances: Tolerances) -> bool:
    if format_name == "coco":
        return _are_equal_rles(*values)
    if format_name == "cityscapes":
        return _are_equal_polygons(values, tolerances)
    return False


def _are_equal_rles(written: Any, read_back: Any) -> bool:
    if not (isinstance(written, dict) and isinstance(read_back, dict)):
        return False
    if "counts" not in written or "counts" not in read_back:
        return False
    return bool(written["counts"] == read_back["counts"] and written["size"] == read_back["size"])


def _are_equal_polygons(values: tuple[Any, Any], tolerances: Tolerances) -> bool:
    written, read_back = values
    if not _are_rle_and_polygon(written, read_back):
        return False
    expected = mask_to_polygon(rle_to_mask(written), tolerances.polygon_simplify_px)
    polygon = read_back["polygon"]
    if not isinstance(polygon, list) or len(polygon) != len(expected):
        return False
    return all(
        _are_close_vertices(first, second, tolerances.polygon_tolerance)
        for first, second in zip(expected, polygon, strict=True)
    )


def _are_rle_and_polygon(written: Any, read_back: Any) -> bool:
    are_dicts = isinstance(written, dict) and isinstance(read_back, dict)
    return are_dicts and "counts" in written and "polygon" in read_back


def _are_close_vertices(first: Sequence[Any], second: Sequence[Any], tolerance: float) -> bool:
    return math.isclose(float(first[0]), float(second[0]), abs_tol=tolerance) and math.isclose(
        float(first[1]), float(second[1]), abs_tol=tolerance
    )


def preservation_by_format(
    rows: Sequence[Row], records_by_format: Mapping[str, Sequence[Record]], comparison: Comparison
) -> dict[str, dict[str, float]]:
    """Return the preservation rates of each format; comparison.format_name is replaced."""
    return {
        format_name: rates_of_format(rows, records, comparison._replace(format_name=format_name))
        for format_name, records in records_by_format.items()
    }
