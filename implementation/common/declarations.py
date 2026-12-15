"""The declarations of experiments/: their content, their sha256 and their status.

The file of a declaration is named `<id>.v<version>.toml`, after its
`[declaration]` table.
"""

import hashlib
import tomllib
from pathlib import Path
from typing import Any, NamedTuple

from implementation.common.cli import StopConditionError

APPROVED = "approved"


class Declaration(NamedTuple):
    """A declaration as a run reads it."""

    path: Path
    sha256: str
    content: dict[str, Any]


def read_declaration(path: Path) -> Declaration:
    """Read a declaration. Refuse a file name that differs from its id and version."""
    raw = path.read_bytes()
    declaration = Declaration(path, hashlib.sha256(raw).hexdigest(), tomllib.loads(raw.decode()))
    if path.name != f"{name_of(declaration)}.toml":
        raise StopConditionError(f"{path.name} must be named {name_of(declaration)}.toml")
    return declaration


def name_of(declaration: Declaration) -> str:
    """Return `<id>.v<version>`: the name of the declaration and of the folder of its run."""
    table = declaration.content["declaration"]
    return f"{table['id']}.v{table['version']}"


def require_approved(declaration: Declaration) -> None:
    """Refuse a declaration that the owner has not approved."""
    status = declaration.content["declaration"]["status"]
    if status != APPROVED:
        raise StopConditionError(f"{declaration.path} is {status!r}: the owner approves it")
