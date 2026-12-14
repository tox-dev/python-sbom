"""PEP 517 backends that request python-sbom only for builds that use it."""

from __future__ import annotations

from ._backend import Backend as Backend
from ._backend import __getattr__ as __getattr__
