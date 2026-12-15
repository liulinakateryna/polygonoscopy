"""The checksum lists of the input data, in manifests/, and the check of a file against them.

A list has the form that `sha256sum` writes: the digest, a space, a space or
`*`, and the path of the file under DATA. The list of the dataset `coco/val2017`
is `manifests/coco-val2017.sha256`.
"""

import hashlib
from collections.abc import Iterable
from pathlib import Path
from typing import NamedTuple

from implementation.common.cli import StopConditionError

MANIFESTS = Path(__file__).resolve().parents[2] / "manifests"
DIGEST_LENGTH = 64
HEX_DIGITS = frozenset("0123456789abcdef")
CHUNK_BYTES = 1 << 20


class ChecksumList(NamedTuple):
    """The checksum list of a dataset."""

    dataset_id: str
    path: Path
    sha256: str
    files: dict[str, str]
    """The sha256 of each file, by its path under DATA."""


def read_checksum_list(dataset_id: str) -> ChecksumList:
    """Read the checksum list of a dataset from manifests/."""
    path = MANIFESTS / f"{dataset_id.replace('/', '-')}.sha256"
    if not path.is_file():
        raise StopConditionError(f"{dataset_id} has no checksum list: {path.name} is missing")
    lines = path.read_text(encoding="utf-8").splitlines()
    files = dict(_parse_line(line, path) for line in lines if line)
    return ChecksumList(dataset_id, path, sha256_of_file(path), files)


def _parse_line(line: str, path: Path) -> tuple[str, str]:
    digest = line[:DIGEST_LENGTH]
    separator = line[DIGEST_LENGTH : DIGEST_LENGTH + 2]
    relative_path = line[DIGEST_LENGTH + 2 :]
    if not _is_sha256sum_line(digest, separator, relative_path):
        raise StopConditionError(f"{path.name} has a line that is not in the form of sha256sum")
    return relative_path, digest


def _is_sha256sum_line(digest: str, separator: str, relative_path: str) -> bool:
    is_digest = len(digest) == DIGEST_LENGTH and set(digest) <= HEX_DIGITS
    return is_digest and separator in {"  ", " *"} and bool(relative_path)


def sha256_of_file(path: Path) -> str:
    """Return the sha256 of the content of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_by_name(checksum_list: ChecksumList, names: Iterable[str]) -> dict[str, str]:
    """Return the path under DATA of each file name. Refuse a name that is not unique."""
    paths_by_name: dict[str, list[str]] = {}
    for relative_path in checksum_list.files:
        paths_by_name.setdefault(Path(relative_path).name, []).append(relative_path)
    found: dict[str, str] = {}
    for name in names:
        paths = paths_by_name.get(name, [])
        if len(paths) != 1:
            raise StopConditionError(f"{checksum_list.path.name}: {len(paths)} files named {name}")
        found[name] = paths[0]
    return found


def verify_files(
    checksum_list: ChecksumList, data_root: Path, relative_paths: Iterable[str]
) -> None:
    """Refuse to go on when a file under DATA differs from its checksum list."""
    for relative_path in relative_paths:
        if sha256_of_file(data_root / relative_path) != checksum_list.files[relative_path]:
            raise StopConditionError(f"{relative_path} differs from {checksum_list.path.name}")
