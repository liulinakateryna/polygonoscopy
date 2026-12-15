"""The inputs of the study: the objects of the pipeline and the sizes of their images.

Each file is checked against the checksum list of its dataset before it is read.
"""

import logging
from collections.abc import Mapping
from pathlib import Path
from typing import Any, NamedTuple

from PIL import Image

from implementation.common.checksums import (
    ChecksumList,
    find_by_name,
    read_checksum_list,
    verify_files,
)
from implementation.common.cli import StopConditionError
from implementation.common.files import read_jsonl
from implementation.formats.detections import Detections

logger = logging.getLogger(__name__)


class Inputs(NamedTuple):
    """The objects and images of a run, and the checksum lists that vouch for them."""

    detections: Detections
    checksum_lists: tuple[ChecksumList, ...]


def read_inputs(data: Mapping[str, Any], data_root: Path) -> Inputs:
    """Read the objects and the image sizes that the [data] table of a declaration names."""
    objects_list = read_checksum_list(data["objects"])
    rows = _read_objects(objects_list, data_root)
    images_list = read_checksum_list(data["images"])
    image_files = list(dict.fromkeys(row["image_file"] for row in rows))
    image_paths = find_by_name(images_list, image_files)
    verify_files(images_list, data_root, image_paths.values())
    sizes = {name: _size_of(data_root / path) for name, path in image_paths.items()}
    logger.info("%d objects on %d images, checked against their lists", len(rows), len(sizes))
    return Inputs(Detections(rows, sizes), (objects_list, images_list))


def _read_objects(checksum_list: ChecksumList, data_root: Path) -> list[dict[str, Any]]:
    if len(checksum_list.files) != 1:
        raise StopConditionError(f"{checksum_list.dataset_id} must hold one JSON Lines file")
    relative_path = next(iter(checksum_list.files))
    verify_files(checksum_list, data_root, [relative_path])
    return read_jsonl(data_root / relative_path)


def _size_of(path: Path) -> tuple[int, int]:
    with Image.open(path) as image:
        width, height = image.size
    return width, height
