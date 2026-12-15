"""Checksum lists, declarations, provenance and statistics refuse what they must refuse."""

from pathlib import Path

import numpy as np
import pytest

from implementation.common import checksums
from implementation.common.checksums import (
    find_by_name,
    read_checksum_list,
    sha256_of_file,
    verify_files,
)
from implementation.common.cli import StopConditionError
from implementation.common.declarations import read_declaration, require_approved
from implementation.common.records import RunName, read_provenance, require_clean_tree
from implementation.common.stats import describe

DIGEST = "a" * 64


@pytest.fixture
def manifests(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "manifests"
    folder.mkdir()
    monkeypatch.setattr(checksums, "MANIFESTS", folder)
    return folder


def test_a_list_reads_both_forms_of_sha256sum(manifests: Path) -> None:
    text = f"{DIGEST}  images/one.jpg\n{DIGEST} *images/two.jpg\n"
    (manifests / "toy-images.sha256").write_text(text, encoding="utf-8")
    listed = read_checksum_list("toy/images")
    assert listed.files == {"images/one.jpg": DIGEST, "images/two.jpg": DIGEST}


def test_a_malformed_line_stops_the_run(manifests: Path) -> None:
    (manifests / "toy-images.sha256").write_text("not a digest\n", encoding="utf-8")
    with pytest.raises(StopConditionError):
        read_checksum_list("toy/images")


def test_a_missing_list_stops_the_run(manifests: Path) -> None:
    with pytest.raises(StopConditionError):
        read_checksum_list("toy/absent")


def test_a_changed_file_stops_the_run(manifests: Path, tmp_path: Path) -> None:
    data = tmp_path / "data"
    data.mkdir()
    (data / "one.jpg").write_bytes(b"pixels")
    digest = sha256_of_file(data / "one.jpg")
    (manifests / "toy-images.sha256").write_text(f"{digest}  one.jpg\n", encoding="utf-8")
    listed = read_checksum_list("toy/images")
    verify_files(listed, data, ["one.jpg"])
    (data / "one.jpg").write_bytes(b"other pixels")
    with pytest.raises(StopConditionError):
        verify_files(listed, data, ["one.jpg"])


def test_a_file_name_must_be_unique_in_its_list(manifests: Path) -> None:
    text = f"{DIGEST}  a/one.jpg\n{DIGEST}  b/one.jpg\n"
    (manifests / "toy-images.sha256").write_text(text, encoding="utf-8")
    with pytest.raises(StopConditionError):
        find_by_name(read_checksum_list("toy/images"), ["one.jpg"])


def _declaration(folder: Path, file_name: str, status: str) -> Path:
    path = folder / file_name
    text = f'[declaration]\nid = "toy"\nversion = 1\ndate = "2026-12-15"\nstatus = "{status}"\n'
    path.write_text(text, encoding="utf-8")
    return path


def test_a_declaration_is_named_after_its_id_and_version(tmp_path: Path) -> None:
    with pytest.raises(StopConditionError):
        read_declaration(_declaration(tmp_path, "toy.v2.toml", "draft"))


def test_only_an_approved_declaration_runs(tmp_path: Path) -> None:
    with pytest.raises(StopConditionError):
        require_approved(read_declaration(_declaration(tmp_path, "toy.v1.toml", "draft")))
    require_approved(read_declaration(_declaration(tmp_path, "toy.v1.toml", "approved")))


def test_a_run_needs_its_provenance_and_a_clean_tree() -> None:
    with pytest.raises(StopConditionError):
        read_provenance({"RUN_CODE_REVISION": "abc", "RUN_TREE_DIRTY": "", "RUN_IMAGE_ID": "i"})
    dirty = read_provenance(
        {"RUN_CODE_REVISION": "abc", "RUN_TREE_DIRTY": "3", "RUN_IMAGE_ID": "i"}
    )
    with pytest.raises(StopConditionError):
        require_clean_tree(dirty)


def test_a_run_folder_is_named_after_date_dataset_kind_and_commit() -> None:
    name = RunName("2026-12-15T10:00:00+00:00", "toy/objects", "study", "0123456789abcdef")
    assert name.run_id() == "20261215-toy-objects-study-0123456"


def test_describe_gives_the_statistics_of_numpy() -> None:
    summary = describe(np.array([1.0, 2.0, 3.0, 4.0]))
    expected = {
        "n": 4,
        "mean": 2.5,
        "std": 1.25**0.5,
        "min": 1.0,
        "p50": 2.5,
        "p95": 3.85,
        "max": 4.0,
    }
    assert summary == pytest.approx(expected)
