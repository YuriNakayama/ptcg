"""Assign pytest scope markers from the top-level test directory.

Tests are classified by execution scope via their directory (`tests/unit`,
`tests/integration`, `tests/e2e`). Rather than decorate every module, the scope
marker is derived from the path here: anything under `tests/integration/` gets
`integration`, anything under `tests/e2e/` gets `e2e`. `unit` intentionally
stays unmarked. CI runs `-m "not slow and not integration and not e2e"`, so this
is what keeps engine-dependent e2e tests (which import the native `cg` module)
out of the fast slice.
"""

from __future__ import annotations

from pathlib import Path

import pytest

_SCOPE_MARKERS = ("integration", "e2e")
_TESTS_ROOT = Path(__file__).resolve().parent


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        rel = Path(item.fspath).resolve().relative_to(_TESTS_ROOT)
        scope = rel.parts[0] if rel.parts else ""
        if scope in _SCOPE_MARKERS:
            item.add_marker(getattr(pytest.mark, scope))
