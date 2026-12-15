"""The round-trip through each format: write the objects, then read them back."""

from collections.abc import Callable
from functools import partial
from pathlib import Path

from implementation.formats import cityscapes, coco, voc, yolo
from implementation.formats.detections import Detections, Record
from implementation.studies.metadata_preservation.parameters import Parameters

Writer = Callable[[Detections, Path], None]
Reader = Callable[[Path, Detections], list[Record]]

READERS: dict[str, Reader] = {
    "coco": coco.read,
    "voc": voc.read,
    "yolo": yolo.read,
    "cityscapes": cityscapes.read,
}


def write_formats(detections: Detections, outputs: Path, parameters: Parameters) -> None:
    """Write the objects in each format of the declaration, to outputs/<format>/."""
    writers = _writers(parameters)
    for format_name in parameters.formats:
        writers[format_name](detections, outputs / format_name)


def _writers(parameters: Parameters) -> dict[str, Writer]:
    return {
        "coco": partial(coco.write, classes=parameters.classes),
        "voc": voc.write,
        "yolo": partial(yolo.write, classes=parameters.classes),
        "cityscapes": partial(
            cityscapes.write, simplify_px=parameters.tolerances.polygon_simplify_px
        ),
    }


def read_formats(
    detections: Detections, outputs: Path, parameters: Parameters
) -> dict[str, list[Record]]:
    """Read each format back from outputs/<format>/: one record for each object."""
    return {
        format_name: READERS[format_name](outputs / format_name, detections)
        for format_name in parameters.formats
    }
