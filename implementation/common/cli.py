"""The command line of a slice: its commands, the log, the folders and the end of a run.

A slice runs as `python -m implementation.<slice> <command> <declaration>`. The
progress log goes to stderr. The end of a run goes to stdout. The exit code is
0 on success, 1 on a stop condition and 2 on a usage error.
"""

import argparse
import json
import logging
import os
import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

Command = Callable[[Path], Mapping[str, Any]]


class StopConditionError(Exception):
    """A run stops: an input differs from its list, or a rule refuses the run."""


def run_command(description: str, commands: Mapping[str, Command]) -> int:
    """Run the command that the command line names, and return the exit code."""
    arguments = _parse(description, commands)
    try:
        summary = commands[arguments.command](arguments.declaration)
    except StopConditionError as stop:
        logger.error("%s", stop)
        return 1
    finish(summary)
    return 0


def _parse(description: str, commands: Mapping[str, Command]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("command", choices=sorted(commands))
    parser.add_argument("declaration", type=Path, help="a declaration in experiments/")
    arguments = parser.parse_args()
    logging.basicConfig(level=logging.INFO, stream=sys.stderr, format="%(name)s: %(message)s")
    return arguments


def read_folder(variable: str) -> Path:
    """Return the folder that an environment variable names: DATA, MODELS or DERIVED."""
    value = os.environ.get(variable, "")
    if not value:
        raise StopConditionError(f"{variable} is not set: run the study through its make target")
    return Path(value)


def finish(summary: Mapping[str, Any]) -> None:
    """Write the end of a run to stdout."""
    print(json.dumps(summary, indent=2, sort_keys=True))
