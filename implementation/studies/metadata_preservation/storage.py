"""Storage: the bytes that each format writes for the objects of a run (size_cost.csv)."""

from pathlib import Path

import pandas as pd

from implementation.studies.metadata_preservation.tables import Preservation

BYTES_DECIMALS = 2


def storage_table(outputs: Path, preservation: Preservation, n_objects: int) -> pd.DataFrame:
    """Return, for each format: its bytes and files, the bytes per object and its field counts."""
    rows = []
    for name, supported in preservation.declarative.items():
        total_bytes, n_files = _bytes_and_files(outputs / name)
        rows.append(
            {
                "format": name,
                "total_bytes": total_bytes,
                "n_files": n_files,
                "n_objects": n_objects,
                "bytes_per_object": round(total_bytes / n_objects, BYTES_DECIMALS)
                if n_objects
                else 0,
                "fields_declarative": sum(supported),
                "fields_roundtrip": sum(preservation.preserved[name]),
            }
        )
    return pd.DataFrame(rows)


def _bytes_and_files(folder: Path) -> tuple[int, int]:
    files = [path for path in folder.rglob("*") if path.is_file()] if folder.exists() else []
    return sum(path.stat().st_size for path in files), len(files)
