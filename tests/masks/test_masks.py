"""A mask decodes from its RLE, and converts to a polygon and back."""

import numpy as np
from pycocotools import mask as coco_mask

from implementation.masks.polygon import mask_to_polygon, polygon_to_mask
from implementation.masks.rle import rle_to_mask


def _rectangle() -> np.ndarray:
    mask = np.zeros((10, 12), dtype=bool)
    mask[2:6, 3:9] = True
    return mask


def test_an_rle_decodes_to_its_mask() -> None:
    encoded = coco_mask.encode(np.asfortranarray(_rectangle().astype(np.uint8)))
    rle = {"size": list(encoded["size"]), "counts": encoded["counts"].decode("utf-8")}
    assert np.array_equal(rle_to_mask(rle), _rectangle())


def test_a_rectangle_gives_its_four_corner_pixels() -> None:
    polygon = mask_to_polygon(_rectangle(), simplify_px=1.0)
    assert sorted(map(tuple, polygon)) == [(3.0, 2.0), (3.0, 5.0), (8.0, 2.0), (8.0, 5.0)]


def test_an_empty_mask_gives_no_polygon() -> None:
    assert mask_to_polygon(np.zeros((4, 4), dtype=bool), simplify_px=1.0) == []


def test_a_polygon_of_pixel_corners_fills_back_its_rectangle() -> None:
    polygon = mask_to_polygon(_rectangle(), simplify_px=1.0)
    assert np.array_equal(polygon_to_mask(polygon, 10, 12), _rectangle())


def test_fewer_than_three_vertices_fill_nothing() -> None:
    assert not polygon_to_mask([[1.0, 1.0], [5.0, 5.0]], 8, 8).any()
