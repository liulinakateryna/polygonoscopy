"""The parameters of the study, as its declaration states them."""

from collections.abc import Mapping
from typing import Any, NamedTuple

from implementation.common.cli import StopConditionError

SUPPORTED_FORMATS = frozenset({"coco", "voc", "yolo", "cityscapes"})
# The formats whose mask the fidelity measures with a mask IoU.
MASK_FORMATS = frozenset({"coco", "cityscapes"})


class Tolerances(NamedTuple):
    """The largest differences that still count as the same value after a round-trip."""

    float_tolerance: float
    bbox_pixel_tolerance: float
    polygon_tolerance: float
    polygon_simplify_px: float


class Solidity(NamedTuple):
    """The exploratory analysis of the mask loss: its format and how many worst objects it lists."""

    mask_format: str
    worst_count: int


class Parameters(NamedTuple):
    """The formats, fields and classes of the study, and its decision rules."""

    formats: tuple[str, ...]
    fields: tuple[str, ...]
    classes: tuple[str, ...]
    tolerances: Tolerances
    per_field_threshold: float
    declarative: dict[str, frozenset[str]]
    solidity: Solidity


def read_parameters(content: Mapping[str, Any]) -> Parameters:
    """Read the parameters from the content of a declaration, and check them."""
    table = content["parameters"]
    parameters = Parameters(
        formats=tuple(table["formats"]),
        fields=tuple(table["fields"]),
        classes=tuple(table["classes"]),
        tolerances=Tolerances(
            float(table["float_tolerance"]),
            float(table["bbox_pixel_tolerance"]),
            float(table["polygon_tolerance"]),
            float(table["polygon_simplify_px"]),
        ),
        per_field_threshold=float(table["per_field_threshold"]),
        declarative={name: frozenset(content["declarative"][name]) for name in table["formats"]},
        solidity=Solidity(
            str(table["solidity"]["mask_format"]), int(table["solidity"]["worst_count"])
        ),
    )
    _check(parameters)
    return parameters


def _check(parameters: Parameters) -> None:
    unknown_formats = set(parameters.formats) - SUPPORTED_FORMATS
    if unknown_formats:
        raise StopConditionError(f"the study has no writer for {sorted(unknown_formats)}")
    for format_name, fields in parameters.declarative.items():
        if not fields <= set(parameters.fields):
            raise StopConditionError(f"[declarative] {format_name} names a field outside the list")
    _check_solidity(parameters.solidity, parameters.formats)


def _check_solidity(solidity: Solidity, formats: tuple[str, ...]) -> None:
    if solidity.mask_format not in set(formats) & MASK_FORMATS:
        raise StopConditionError(f"[parameters.solidity] {solidity.mask_format} keeps no mask")
    if solidity.worst_count < 1:
        raise StopConditionError("[parameters.solidity] worst_count must be at least 1")
