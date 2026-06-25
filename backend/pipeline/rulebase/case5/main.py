"""Dragapult ex (Phantom Dive) deck — Kaggle entrypoint (thin wrapper).

The agent body lives in the `baseline/` subpackage. On Kaggle the tar.gz is
extracted to the working directory, so `baseline` is importable as a top-level
name once cwd is on sys.path. See .claude/rules/backend/submit.md.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

from baseline.agent import agent  # noqa: E402

__all__ = ["agent"]
