"""The objects that a writer receives, and their grouping by image."""

from collections.abc import Mapping, Sequence
from typing import Any, NamedTuple

Row = Mapping[str, Any]
"""An object as the pipeline recorded it: the keys of its JSON Lines record."""

Record = dict[str, Any]
"""The fields of an object that a reader read back."""


class Detections(NamedTuple):
    """The objects of a run, and the size of each image as (width, height)."""

    rows: Sequence[Row]
    image_sizes: Mapping[str, tuple[int, int]]


def group_by_image(rows: Sequence[Row]) -> dict[str, list[Row]]:
    """Return the objects of each image file, in the order of their first appearance."""
    groups: dict[str, list[Row]] = {}
    for row in rows:
        groups.setdefault(row["image_file"], []).append(row)
    return groups


def positions_by_image(rows: Sequence[Row]) -> dict[str, list[int]]:
    """Return the positions of the objects of each image file, in the same order."""
    positions: dict[str, list[int]] = {}
    for position, row in enumerate(rows):
        positions.setdefault(row["image_file"], []).append(position)
    return positions
