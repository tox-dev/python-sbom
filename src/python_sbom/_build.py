"""Activation of python-sbom build hooks."""

from __future__ import annotations

import os


def disabled() -> bool:
    return os.environ.get("PYTHON_SBOM_DISABLE") == "1"


def wrapped(backend: str) -> bool:
    # The wrapper embeds the SBOM itself after the backend returns.
    return backend == "python_sbom.backend" or backend.startswith("python_sbom_backend:")


__all__ = [
    "disabled",
    "wrapped",
]
