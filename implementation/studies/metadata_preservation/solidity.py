"""Solidity: does the mask loss of a format follow the shape of an object?

The exploratory analysis that the paper reports. For each object that a format
keeps with a mask IoU: the area of the original mask, its log10, the area of
the box around the mask, and the solidity (mask area / box area). Then the
Pearson and the Spearman correlation of each with the mask IoU, and the
objects with the lowest mask IoU.
"""

from collections.abc import Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd
from scipy import stats

from implementation.formats.detections import Row
from implementation.masks.rle import rle_to_mask

PREDICTORS = ("area_px", "log_area", "bbox_area", "solidity")
AREA_QUARTILES = ["Q1 (smallest)", "Q2", "Q3", "Q4 (largest)"]
WORST_COLUMNS = ["object_idx", "mask_iou", "area_px", "solidity"]


def solidity_table(rows: Sequence[Row], fidelity: pd.DataFrame, mask_format: str) -> pd.DataFrame:
    """Return the mask IoU and the shape of the mask of each object that the format measures."""
    of_format = fidelity[fidelity["format"] == mask_format]
    measured = of_format[of_format["mask_iou"].notna()]
    shapes = [
        _shape_of(int(position), float(iou), rows[int(position)])
        for position, iou in zip(measured["object_idx"], measured["mask_iou"], strict=True)
    ]
    table = pd.DataFrame([shape for shape in shapes if shape is not None])
    table["area_quartile"] = pd.qcut(table["area_px"], len(AREA_QUARTILES), labels=AREA_QUARTILES)
    return table


def _shape_of(position: int, mask_iou: float, row: Row) -> dict[str, Any] | None:
    segmentation = row.get("segmentation_mask")
    if not segmentation:
        return None
    mask = rle_to_mask(segmentation)
    area_px = int(mask.sum())
    if area_px == 0:
        return None
    box_area_px = _box_area_px(mask)
    return {
        "object_idx": position,
        "mask_iou": mask_iou,
        "area_px": area_px,
        "log_area": float(np.log10(area_px + 1)),
        "bbox_area": int(box_area_px),
        "solidity": float(area_px / box_area_px),
    }


def _box_area_px(mask: npt.NDArray[np.bool_]) -> np.int64:
    """The pixels of the smallest axis-aligned box around a mask, both ends included."""
    row_indices, column_indices = np.where(mask)
    height_px = row_indices.max() - row_indices.min() + 1
    width_px = column_indices.max() - column_indices.min() + 1
    return np.int64(height_px * width_px)


def correlation_table(table: pd.DataFrame) -> pd.DataFrame:
    """Return the Pearson and the Spearman correlation of each predictor with the mask IoU."""
    return pd.DataFrame([_correlation_of(table, predictor) for predictor in PREDICTORS])


def _correlation_of(table: pd.DataFrame, predictor: str) -> dict[str, Any]:
    pearson = stats.pearsonr(table[predictor], table["mask_iou"])
    spearman = stats.spearmanr(table[predictor], table["mask_iou"])
    return {
        "predictor": predictor,
        "n": len(table),
        "pearson_r": float(pearson.statistic),
        "pearson_p": float(pearson.pvalue),
        "spearman_r": float(spearman.statistic),
        "spearman_p": float(spearman.pvalue),
    }


def worst_table(table: pd.DataFrame, worst_count: int) -> pd.DataFrame:
    """Return the objects with the lowest mask IoU, the lowest first."""
    return table.nsmallest(worst_count, "mask_iou")[WORST_COLUMNS]
