"""The preservation tables: declarative support and round-trip preservation, by field and format.

mpr_per_field.csv has one row for each field. mpr_table.csv has one row for
each format: the number of supported and of preserved fields, and their ratios
to the number of fields, rounded to four decimals.
"""

from collections.abc import Mapping, Sequence
from typing import Any, NamedTuple

import pandas as pd

from implementation.formats.detections import Record, Row
from implementation.studies.metadata_preservation.parameters import Parameters
from implementation.studies.metadata_preservation.roundtrip import (
    Comparison,
    passes,
    preservation_by_format,
)

RATIO_DECIMALS = 4


class Preservation(NamedTuple):
    """Declarative support and round-trip preservation of each field, by format."""

    fields: tuple[str, ...]
    declarative: dict[str, list[bool]]
    rates: dict[str, dict[str, float]]
    preserved: dict[str, list[bool]]


def measure_preservation(
    rows: Sequence[Row], records_by_format: Mapping[str, Sequence[Record]], parameters: Parameters
) -> Preservation:
    """Compare the objects with what each format read back, and apply the per-field threshold."""
    comparison = Comparison("", parameters.fields, parameters.tolerances)
    rates = preservation_by_format(rows, records_by_format, comparison)
    return Preservation(
        fields=parameters.fields,
        declarative={
            name: [field in parameters.declarative[name] for field in parameters.fields]
            for name in parameters.formats
        },
        rates=rates,
        preserved={
            name: [
                passes(rates[name][field], parameters.per_field_threshold)
                for field in parameters.fields
            ]
            for name in parameters.formats
        },
    )


def per_field_table(preservation: Preservation) -> pd.DataFrame:
    """Return mpr_per_field: for each field and format, the declarative and round-trip results."""
    columns: dict[str, list[Any]] = {"field": list(preservation.fields)}
    for name, supported in preservation.declarative.items():
        columns[f"{name}_declarative"] = [_yes_no(value) for value in supported]
        columns[f"{name}_roundtrip_rate"] = [
            round(preservation.rates[name][field], RATIO_DECIMALS) for field in preservation.fields
        ]
        columns[f"{name}_roundtrip"] = [_yes_no(value) for value in preservation.preserved[name]]
    return pd.DataFrame(columns)


def _yes_no(value: bool) -> str:
    return "yes" if value else "no"


def summary_table(preservation: Preservation) -> pd.DataFrame:
    """Return mpr_table: the supported and preserved fields of each format, counts and ratios."""
    total = len(preservation.fields)
    return pd.DataFrame(
        [
            {
                "format": name,
                "declarative_supported": sum(supported),
                "declarative_total": total,
                "declarative_ratio": round(sum(supported) / total, RATIO_DECIMALS),
                "roundtrip_supported": sum(preservation.preserved[name]),
                "roundtrip_total": total,
                "roundtrip_ratio": round(sum(preservation.preserved[name]) / total, RATIO_DECIMALS),
            }
            for name, supported in preservation.declarative.items()
        ]
    )
