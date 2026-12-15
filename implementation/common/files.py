"""The files that the studies read and write: JSON Lines records and CSV tables."""

import json
from pathlib import Path
from typing import Any

import pandas as pd


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """Read one record from each line of a JSON Lines file. Skip the blank lines."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def write_csv(table: pd.DataFrame, path: Path) -> None:
    """Write a table as CSV with pandas, without the index and with LF on every system."""
    path.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(path, index=False, lineterminator="\n")
