"""The provenance of a run and its record, `runs/<run id>/results.json`.

The Makefile passes the provenance to the container: RUN_CODE_REVISION,
RUN_TREE_DIRTY (the number of changed files) and RUN_IMAGE_ID. A record counts
as a result only when the tree was clean.
"""

import importlib.metadata
import json
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple

from implementation.common.checksums import sha256_of_file
from implementation.common.cli import StopConditionError

REPOSITORY = Path(__file__).resolve().parents[2]
RECORD_NAME = "results.json"


def read_provenance(environment: Mapping[str, str]) -> dict[str, Any]:
    """Return the code revision, whether the tree was dirty and the image id."""
    revision = environment.get("RUN_CODE_REVISION", "")
    changed_files = environment.get("RUN_TREE_DIRTY", "")
    image_id = environment.get("RUN_IMAGE_ID", "")
    if not (revision and changed_files.isdigit() and image_id):
        raise StopConditionError("the provenance is missing: run the study through its make target")
    return {"code_revision": revision, "tree_dirty": changed_files != "0", "image_id": image_id}


def require_clean_tree(provenance: Mapping[str, Any]) -> None:
    """Refuse a run from a tree with changes that are not committed."""
    if provenance["tree_dirty"]:
        raise StopConditionError("the tree has changes that are not committed: commit, then run")


def now_utc() -> str:
    """Return the current time in UTC, in ISO 8601 to the second."""
    return datetime.now(UTC).replace(microsecond=0).isoformat()


def versions_of(distributions: Iterable[str]) -> dict[str, str]:
    """Return the installed version of each Python distribution."""
    return {name: importlib.metadata.version(name) for name in distributions}


def sha256_of_modules() -> dict[str, str]:
    """Return the sha256 of each Python module of implementation/, by its path."""
    modules = sorted((REPOSITORY / "implementation").rglob("*.py"))
    return {str(path.relative_to(REPOSITORY)): sha256_of_file(path) for path in modules}


class RunName(NamedTuple):
    """The parts of the name of the folder of a run: `<yyyymmdd>-<dataset>-<kind>-<commit7>`."""

    started: str
    dataset_id: str
    kind: str
    revision: str

    def run_id(self) -> str:
        """Return the name of the folder of the run."""
        date = self.started[:10].replace("-", "")
        return f"{date}-{self.dataset_id.replace('/', '-')}-{self.kind}-{self.revision[:7]}"


def write_record(run_id: str, record: Mapping[str, Any]) -> Path:
    """Write the record of a run to runs/<run id>/results.json and return its path."""
    folder = REPOSITORY / "runs" / run_id
    folder.mkdir(parents=True, exist_ok=False)
    path = folder / RECORD_NAME
    path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path
