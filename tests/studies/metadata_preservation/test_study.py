"""The rules of the round-trip, the fidelity metrics and the declaration of the study."""

from pathlib import Path

import numpy as np
import pytest

from implementation.common.declarations import read_declaration
from implementation.studies.metadata_preservation.fidelity import bbox_iou, bbox_l1_px, mask_iou
from implementation.studies.metadata_preservation.parameters import Tolerances, read_parameters
from implementation.studies.metadata_preservation.roundtrip import Comparison, is_preserved, passes

REPOSITORY = Path(__file__).resolve().parents[3]
TOLERANCES = Tolerances(1e-3, 1.0, 1e-3, 1.0)


def _comparison(format_name: str) -> Comparison:
    return Comparison(format_name, ("object_id",), TOLERANCES)


@pytest.mark.parametrize(
    ("field", "values", "expected"),
    [
        ("object_id", ("7", 7), False),
        ("object_id", ("7", "7"), True),
        ("timestamp", ("2026", None), False),
        ("detection_confidence", (0.5, 0.5009), True),
        ("detection_confidence", (0.5, 0.502), False),
        ("detection_confidence", (0.5, "high"), False),
        ("bbox_coordinates", ([1.0, 2.0, 3.0, 4.0], [1.9, 2.0, 3.0, 4.0]), True),
        ("bbox_coordinates", ([1.0, 2.0, 3.0, 4.0], [2.1, 2.0, 3.0, 4.0]), False),
        ("bbox_coordinates", ([1.0, 2.0, 3.0, 4.0], [1.0, 2.0, 3.0]), False),
        ("unknown_field", ("a", "a"), False),
    ],
)
def test_a_field_is_preserved_by_its_rule(
    field: str, values: tuple[object, object], expected: bool
) -> None:
    assert is_preserved(field, values, _comparison("coco")) is expected


def test_a_mask_is_preserved_only_in_coco_and_cityscapes() -> None:
    rle = {"size": [2, 2], "counts": "04"}
    assert is_preserved("segmentation_mask", (rle, dict(rle)), _comparison("coco"))
    assert not is_preserved("segmentation_mask", (rle, dict(rle)), _comparison("voc"))


def test_a_rate_passes_at_the_threshold_less_its_margin() -> None:
    assert passes(1.0 - 1e-10, 1.0)
    assert not passes(0.99, 1.0)


def test_the_fidelity_metrics_of_known_boxes_and_masks() -> None:
    assert bbox_iou([0.0, 0.0, 2.0, 2.0], [1.0, 0.0, 2.0, 2.0]) == pytest.approx(1 / 3)
    assert bbox_iou([0.0, 0.0, 0.0, 0.0], [5.0, 5.0, 0.0, 0.0]) == 0.0
    assert bbox_l1_px([0.0, 0.0, 2.0, 2.0], [1.0, 0.0, 2.0, 4.0]) == 0.75
    empty = np.zeros((2, 2), dtype=bool)
    assert mask_iou(empty, empty) == 0.0


def test_the_declaration_of_the_study_reads_and_names_known_formats() -> None:
    declaration = read_declaration(REPOSITORY / "experiments/metadata-preservation.v1.toml")
    parameters = read_parameters(declaration.content)
    assert parameters.formats == ("coco", "voc", "yolo", "cityscapes")
    assert len(parameters.fields) == len(set(parameters.fields))
