"""Commands: `check <declaration>` and `run <declaration>` (see study.py)."""

import sys

from implementation.common.cli import run_command
from implementation.studies.metadata_preservation.study import COMMANDS, DESCRIPTION

sys.exit(run_command(DESCRIPTION, COMMANDS))
