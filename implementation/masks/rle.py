"""COCO run-length encoding (RLE) of a binary mask, decoded with pycocotools."""

from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
from pycocotools import mask as coco_mask


def rle_to_mask(rle: Mapping[str, Any]) -> npt.NDArray[np.bool_]:
    """Decode a COCO RLE with a UTF-8 `counts` string into an H x W boolean mask."""
    encoded = {"size": rle["size"], "counts": rle["counts"].encode("utf-8")}
    mask: npt.NDArray[np.bool_] = coco_mask.decode(encoded).astype(bool)
    return mask
