"""The two commands of the study: check and run.

Both write the files of the study to DERIVED/<declaration name>/: outputs/<format>/
for what each writer wrote, and results/ for the CSV tables. `check` accepts
any declaration and writes no record. `run` needs an approved declaration and a
clean tree, and writes the record runs/<run id>/results.json.
"""

import logging
import os
import shutil
from collections.abc import Sequence
from pathlib import Path
from typing import Any, NamedTuple

import pandas as pd

from implementation.common.checksums import sha256_of_file
from implementation.common.cli import Command, read_folder
from implementation.common.declarations import (
    Declaration,
    name_of,
    read_declaration,
    require_approved,
)
from implementation.common.files import write_csv
from implementation.common.records import (
    RunName,
    now_utc,
    read_provenance,
    require_clean_tree,
    sha256_of_modules,
    versions_of,
    write_record,
)
from implementation.formats.detections import Row
from implementation.studies.metadata_preservation.exchange import read_formats, write_formats
from implementation.studies.metadata_preservation.fidelity import fidelity_summary, fidelity_table
from implementation.studies.metadata_preservation.inputs import Inputs, read_inputs
from implementation.studies.metadata_preservation.metrics import METRICS
from implementation.studies.metadata_preservation.parameters import (
    Parameters,
    Solidity,
    read_parameters,
)
from implementation.studies.metadata_preservation.solidity import (
    correlation_table,
    solidity_table,
    worst_table,
)
from implementation.studies.metadata_preservation.storage import storage_table
from implementation.studies.metadata_preservation.tables import (
    measure_preservation,
    per_field_table,
    summary_table,
)

logger = logging.getLogger(__name__)

DESCRIPTION = "The metadata preservation study of the annotation review paper."
KIND = "metadata-preservation"
# The tables that the result block of a record holds.
RESULT_TABLES = (
    "mpr_table",
    "size_cost",
    "fidelity_summary",
    "solidity_correlation",
    "solidity_worst",
)
LIBRARIES = (
    "numpy",
    "opencv-python-headless",
    "pycocotools",
    "pandas",
    "lxml",
    "pillow",
    "scipy",
)


class Outcome(NamedTuple):
    """What a computation of the study gives: its counts, its result block and its files."""

    counts: dict[str, int]
    result: dict[str, Any]
    files: dict[str, str]


def check(declaration_path: Path) -> dict[str, Any]:
    """Compute the study on any declaration. Write the files, but no record."""
    declaration = read_declaration(declaration_path)
    outcome = _compute(declaration, _inputs_of(declaration))
    return {"counts": outcome.counts, "result": outcome.result, "files": outcome.files}


def run(declaration_path: Path) -> dict[str, Any]:
    """Compute the study on an approved declaration from a clean tree, and record it."""
    started = now_utc()
    declaration = read_declaration(declaration_path)
    require_approved(declaration)
    provenance = read_provenance(os.environ)
    require_clean_tree(provenance)
    inputs = _inputs_of(declaration)
    outcome = _compute(declaration, inputs)
    objects = declaration.content["data"]["objects"]
    run_id = RunName(started, objects, KIND, provenance["code_revision"]).run_id()
    record = _record(declaration, inputs, outcome) | provenance
    record |= {"run_id": run_id, "times": {"started": started, "finished": now_utc()}}
    return {"record": str(write_record(run_id, record)), "result": outcome.result}


COMMANDS: dict[str, Command] = {"check": check, "run": run}


def _inputs_of(declaration: Declaration) -> Inputs:
    return read_inputs(declaration.content["data"], read_folder("DATA"))


def _compute(declaration: Declaration, inputs: Inputs) -> Outcome:
    parameters = read_parameters(declaration.content)
    work = read_folder("DERIVED") / name_of(declaration)
    shutil.rmtree(work, ignore_errors=True)
    tables = _tables(inputs, parameters, work / "outputs")
    _write_tables(tables, work / "results")
    solidity = _solidity_tables(inputs.detections.rows, work / "results", parameters.solidity)
    _write_tables(solidity, work / "results")
    tables |= solidity
    result = {name: tables[name].to_dict("records") for name in RESULT_TABLES}
    return Outcome(_counts_of(inputs, parameters), result, _sha256_of_folder(work))


def _tables(inputs: Inputs, parameters: Parameters, outputs: Path) -> dict[str, pd.DataFrame]:
    detections = inputs.detections
    write_formats(detections, outputs, parameters)
    records = read_formats(detections, outputs, parameters)
    logger.info("wrote and read back %s", ", ".join(parameters.formats))
    preservation = measure_preservation(detections.rows, records, parameters)
    fidelity = fidelity_table(detections.rows, records)
    return {
        "mpr_per_field": per_field_table(preservation),
        "mpr_table": summary_table(preservation),
        "fidelity_per_object": fidelity,
        "fidelity_summary": fidelity_summary(fidelity, parameters.formats),
        "size_cost": storage_table(outputs, preservation, len(detections.rows)),
    }


def _solidity_tables(
    rows: Sequence[Row], results: Path, solidity: Solidity
) -> dict[str, pd.DataFrame]:
    """Compute the solidity analysis from the fidelity file, as the earlier code did.

    The default float parser of pandas can return a mask IoU one bit off the
    written value. The frozen outputs keep that difference; docs/experiments.md
    records it.
    """
    fidelity = pd.read_csv(results / "fidelity_per_object.csv")
    table = solidity_table(rows, fidelity, solidity.mask_format)
    return {
        "solidity_per_object": table,
        "solidity_correlation": correlation_table(table),
        "solidity_worst": worst_table(table, solidity.worst_count),
    }


def _write_tables(tables: dict[str, pd.DataFrame], results: Path) -> None:
    for name, table in tables.items():
        write_csv(table, results / f"{name}.csv")


def _counts_of(inputs: Inputs, parameters: Parameters) -> dict[str, int]:
    return {
        "objects": len(inputs.detections.rows),
        "images": len(inputs.detections.image_sizes),
        "fields": len(parameters.fields),
        "formats": len(parameters.formats),
    }


def _sha256_of_folder(folder: Path) -> dict[str, str]:
    files = sorted(path for path in folder.rglob("*") if path.is_file())
    return {path.relative_to(folder).as_posix(): sha256_of_file(path) for path in files}


def _record(declaration: Declaration, inputs: Inputs, outcome: Outcome) -> dict[str, Any]:
    return {
        "declaration": {"path": declaration.path.as_posix(), "sha256": declaration.sha256},
        "datasets": [
            {
                "id": listed.dataset_id,
                "checksum_list": {"path": f"manifests/{listed.path.name}", "sha256": listed.sha256},
            }
            for listed in inputs.checksum_lists
        ],
        "command": f"make {KIND}",
        "libraries": versions_of(LIBRARIES),
        "modules": sha256_of_modules(),
        "metrics": METRICS,
        "counts": outcome.counts,
        "result": outcome.result,
        "files": outcome.files,
    }
