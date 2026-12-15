"""The shape of a mask, its correlation with the mask IoU and the worst objects."""

import copy
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from pycocotools import mask as coco_mask

from implementation.common.cli import StopConditionError
from implementation.common.declarations import read_declaration
from implementation.studies.metadata_preservation.parameters import Solidity, read_parameters
from implementation.studies.metadata_preservation.solidity import (
    AREA_QUARTILES,
    PREDICTORS,
    WORST_COLUMNS,
    correlation_table,
    solidity_table,
    worst_table,
)

REPOSITORY = Path(__file__).resolve().parents[3]
SIDE_PX = 8


def _rle_of(pixels: list[tuple[int, int]]) -> dict[str, Any]:
    mask = np.zeros((SIDE_PX, SIDE_PX), dtype=np.uint8)
    for row_index, column_index in pixels:
        mask[row_index, column_index] = 1
    encoded = coco_mask.encode(np.asfortranarray(mask))
    return {"size": [SIDE_PX, SIDE_PX], "counts": encoded["counts"].decode("utf-8")}


SHAPES = [
    [(0, 0)],
    [(2, 2), (2, 3), (3, 2)],
    [(4, 0), (5, 1), (6, 2), (7, 3)],
    [(0, 5), (0, 6), (0, 7), (1, 5), (1, 6), (1, 7)],
]
ROWS = [{"segmentation_mask": _rle_of(pixels)} for pixels in SHAPES] + [{"segmentation_mask": None}]
FIDELITY = pd.DataFrame(
    {
        "object_idx": [0, 1, 2, 3, 4, 0],
        "format": ["cityscapes"] * 5 + ["coco"],
        "mask_iou": [0.4, 0.6, 0.7, 0.9, np.nan, 1.0],
    }
)


def test_the_shape_of_known_masks() -> None:
    table = solidity_table(ROWS, FIDELITY, "cityscapes")
    assert table["object_idx"].tolist() == [0, 1, 2, 3]
    assert table["area_px"].tolist() == [1, 3, 4, 6]
    assert table["bbox_area"].tolist() == [1, 4, 16, 6]
    assert table["solidity"].tolist() == [1.0, 0.75, 0.25, 1.0]
    assert table["log_area"].tolist() == pytest.approx(
        [math.log10(area + 1) for area in (1, 3, 4, 6)]
    )
    assert table["area_quartile"].astype(str).tolist() == AREA_QUARTILES


def test_an_object_of_another_format_or_without_iou_is_not_measured() -> None:
    table = solidity_table(ROWS, FIDELITY, "cityscapes")
    assert 4 not in table["object_idx"].tolist()
    assert table["mask_iou"].tolist() == [0.4, 0.6, 0.7, 0.9]


def test_the_correlation_of_each_predictor() -> None:
    correlation = correlation_table(solidity_table(ROWS, FIDELITY, "cityscapes"))
    assert correlation["predictor"].tolist() == list(PREDICTORS)
    assert correlation["n"].tolist() == [4, 4, 4, 4]
    area = correlation.set_index("predictor").loc["area_px"]
    assert area["spearman_r"] == pytest.approx(1.0)


def test_the_worst_objects_come_lowest_first() -> None:
    worst = worst_table(solidity_table(ROWS, FIDELITY, "cityscapes"), 2)
    assert worst.columns.tolist() == WORST_COLUMNS
    assert worst["object_idx"].tolist() == [0, 1]


def test_the_declaration_names_the_solidity_analysis() -> None:
    declaration = read_declaration(REPOSITORY / "experiments/metadata-preservation.v1.toml")
    assert read_parameters(declaration.content).solidity == Solidity("cityscapes", 10)


@pytest.mark.parametrize(("key", "value"), [("mask_format", "voc"), ("worst_count", 0)])
def test_the_study_refuses_a_solidity_analysis_it_cannot_make(key: str, value: object) -> None:
    declaration = read_declaration(REPOSITORY / "experiments/metadata-preservation.v1.toml")
    content = copy.deepcopy(declaration.content)
    content["parameters"]["solidity"][key] = value
    with pytest.raises(StopConditionError):
        read_parameters(content)
