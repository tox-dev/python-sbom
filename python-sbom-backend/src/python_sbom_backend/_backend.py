"""Lazy delegation to the project's native build backend."""

from __future__ import annotations

import os
import sys
from collections.abc import Mapping
from importlib import import_module
from pathlib import Path
from typing import Optional, Protocol, Union

_Settings = Optional[Mapping[str, Union[str, list[str]]]]


class _Hook(Protocol):
    def __call__(self, *arguments: str | _Settings, **keywords: str | _Settings) -> str | list[str]: ...


def __getattr__(name: str) -> Backend:
    modules = {
        "flit": "flit_core.buildapi",
        "hatchling": "hatchling.build",
        "maturin": "maturin",
        "meson": "mesonpy",
        "pdm": "pdm.backend",
        "poetry": "poetry.core.masonry.api",
        "scikit_build": "scikit_build_core.build",
        "setuptools": "setuptools.build_meta",
        "uv": "uv_build",
    }
    if name in modules:
        return Backend(modules[name])
    raise AttributeError(name)


class Backend:
    """
    Add SBOM support to an in-tree build backend.

    :param module_name: import name of the module that provides the native build hooks

    """

    def __init__(self, module_name: str) -> None:
        self._module = module_name

    def __getattr__(self, name: str) -> _Hook:
        native = import_module(self._module)
        if name in {"build_wheel", "build_sdist"} and self._enabled():
            return getattr(import_module("python_sbom.backend").wrap(native), name)
        return getattr(native, name)

    @staticmethod
    def _enabled() -> bool:
        return sys.version_info >= (3, 11) and os.environ.get("PYTHON_SBOM_DISABLE") != "1"

    def get_requires_for_build_wheel(self, config_settings: _Settings = None) -> list[str]:
        """
        Request python-sbom for the wheel build when enabled.

        :param config_settings: settings passed to the native backend
        :returns: the native requirements plus python-sbom when enabled
        :raises ValueError: if the configured version constraint is empty, contains a semicolon or is not a string

        """
        return self._requirements("get_requires_for_build_wheel", config_settings)

    def _requirements(self, name: str, settings: _Settings) -> list[str]:
        hook = getattr(import_module(self._module), name, None)
        requirements = list(hook(settings)) if hook else []
        if not self._enabled():
            return requirements
        with Path("pyproject.toml").open("rb") as stream:
            project = import_module("tomllib").load(stream)
        specifier = project.get("tool", {}).get("python-sbom", {}).get("version-specifier")
        requirement = "python-sbom>=0.6"
        if specifier is not None:
            if not isinstance(specifier, str) or not specifier.strip() or ";" in specifier:
                msg = '[tool.python-sbom] version-specifier must be a version constraint like "==0.6.0" or ">=0.6,<0.8"'
                raise ValueError(msg)
            requirement += f",{specifier}"
        requirements.append(requirement)
        return requirements

    def get_requires_for_build_sdist(self, config_settings: _Settings = None) -> list[str]:
        """
        Request python-sbom for the sdist build when enabled.

        :param config_settings: settings passed to the native backend
        :returns: the native requirements plus python-sbom when enabled
        :raises ValueError: if the configured version constraint is empty, contains a semicolon or is not a string

        """
        return self._requirements("get_requires_for_build_sdist", config_settings)


__all__ = [
    "Backend",
    "__getattr__",
]
