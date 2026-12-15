"""Conversion between a binary mask and one polygon, with OpenCV.

A mask becomes the largest outer contour of its pixels, simplified with the
Douglas-Peucker algorithm. A polygon becomes a mask through `cv2.fillPoly`,
after its vertices are truncated to int32.
"""

import cv2
import numpy as np
import numpy.typing as npt

Polygon = list[list[float]]
MIN_VERTICES = 3


def mask_to_polygon(mask: npt.NDArray[np.bool_], simplify_px: float) -> Polygon:
    """Return the largest outer contour of a mask; an empty list when the mask is empty."""
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return []
    largest = max(contours, key=cv2.contourArea)
    if simplify_px > 0:
        largest = cv2.approxPolyDP(largest, simplify_px, True)
    return [[float(point[0][0]), float(point[0][1])] for point in largest]


def polygon_to_mask(polygon: Polygon, height: int, width: int) -> npt.NDArray[np.bool_]:
    """Fill a polygon into an H x W boolean mask; an empty mask below three vertices."""
    filled = np.zeros((height, width), dtype=np.uint8)
    if len(polygon) < MIN_VERTICES:
        return filled.astype(bool)
    vertices = np.array(polygon, dtype=np.int32).reshape(-1, 1, 2)
    cv2.fillPoly(filled, [vertices], 1)
    return filled.astype(bool)
