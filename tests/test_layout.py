"""The skeleton holds its files and folders, keeps each README short and stores text with LF."""

import json
import os
import tomllib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]

ROOT_FILES = (
    ".dockerignore",
    ".editorconfig",
    ".env.example",
    ".gitattributes",
    ".gitignore",
    "CITATION.cff",
    "CODE_OF_CONDUCT.md",
    "Dockerfile",
    "LICENSE",
    "LICENSES/CC-BY-4.0.txt",
    "Makefile",
    "README.md",
    "SECURITY.md",
    "pyproject.toml",
    "requirements/dev.in",
    "requirements/dev.lock",
    "requirements/run.in",
    "formal/lean-toolchain",
    "formal/lakefile.toml",
    "formal/lake-manifest.json",
    "formal/Polygonoscopy.lean",
)

FOLDERS = (
    "implementation/common",
    "implementation/studies",
    "experiments",
    "manifests",
    "runs",
    "docs",
    "formal",
    "tests",
)

TEXT_SUFFIXES = {".py", ".md", ".toml", ".cff", ".in", ".lock", ".json", ".yml", ".yaml", ".lean"}
TEXT_NAMES = {
    "Makefile",
    "Dockerfile",
    ".gitattributes",
    ".gitignore",
    ".dockerignore",
    "lean-toolchain",
}


@pytest.mark.parametrize("name", ROOT_FILES)
def test_root_file_exists(name: str) -> None:
    assert (REPO / name).is_file(), name


@pytest.mark.parametrize("name", FOLDERS)
def test_folder_exists_and_says_what_it_holds(name: str) -> None:
    folder = REPO / name
    assert folder.is_dir(), name
    assert (folder / "README.md").is_file() or (folder / "__init__.py").is_file(), name


README_MAX_LINES = 10  # The writing rules of the repository.


# Folders that git does not track: its own data and the local build of Lake,
# which holds Mathlib and its dependencies when an editor builds formal/.
UNTRACKED_FOLDERS = {".git", ".lake"}


def _repository_files() -> list[Path]:
    files: list[Path] = []
    for folder, subfolders, names in os.walk(REPO):
        subfolders[:] = [name for name in subfolders if name not in UNTRACKED_FOLDERS]
        files.extend(Path(folder) / name for name in names)
    return files


def test_every_readme_has_at_most_10_lines() -> None:
    too_long = [
        str(path.relative_to(REPO))
        for path in _repository_files()
        if path.name == "README.md"
        and len(path.read_text(encoding="utf-8").splitlines()) > README_MAX_LINES
    ]
    assert too_long == []


def _text_files() -> list[Path]:
    return [
        path
        for path in _repository_files()
        if path.suffix in TEXT_SUFFIXES or path.name in TEXT_NAMES
    ]


def test_text_files_use_lf() -> None:
    with_crlf = [str(p.relative_to(REPO)) for p in _text_files() if b"\r\n" in p.read_bytes()]
    assert with_crlf == []


def test_lean_toolchain_names_the_version_that_the_image_pins() -> None:
    toolchain = (REPO / "formal/lean-toolchain").read_text(encoding="utf-8").strip()
    dockerfile = (REPO / "Dockerfile").read_text(encoding="utf-8")
    version = toolchain.removeprefix("leanprover/lean4:v")
    assert f"ARG LEAN_VERSION={version}\n" in dockerfile, toolchain


def test_lean_manifest_pins_the_mathlib_commit_of_the_lakefile() -> None:
    lakefile = tomllib.loads((REPO / "formal/lakefile.toml").read_text(encoding="utf-8"))
    manifest = json.loads((REPO / "formal/lake-manifest.json").read_text(encoding="utf-8"))
    required = {package["name"]: package["rev"] for package in lakefile["require"]}
    pinned = {package["name"]: package["rev"] for package in manifest["packages"]}
    assert pinned["mathlib"] == required["mathlib"]
