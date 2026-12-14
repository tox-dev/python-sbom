from __future__ import annotations

import sys
from importlib import import_module
from importlib.metadata import requires
from types import SimpleNamespace
from typing import TYPE_CHECKING

import flit_core.buildapi
import pytest

import python_sbom_backend

if TYPE_CHECKING:
    from pathlib import Path
    from types import ModuleType

    from pytest_mock import MockerFixture


@pytest.fixture
def enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "tomllib", import_module("tomllib" if sys.version_info >= (3, 11) else "tomli"))
    monkeypatch.setattr(sys, "version_info", (3, 11))
    monkeypatch.delenv("PYTHON_SBOM_DISABLE", raising=False)


@pytest.mark.parametrize(
    ("name", "module"),
    [
        pytest.param("flit", "flit_core.buildapi", id="flit"),
        pytest.param("hatchling", "hatchling.build", id="hatchling"),
        pytest.param("maturin", "maturin", id="maturin"),
        pytest.param("meson", "mesonpy", id="meson"),
        pytest.param("pdm", "pdm.backend", id="pdm"),
        pytest.param("poetry", "poetry.core.masonry.api", id="poetry"),
        pytest.param("scikit_build", "scikit_build_core.build", id="scikit_build"),
        pytest.param("setuptools", "setuptools.build_meta", id="setuptools"),
        pytest.param("uv", "uv_build", id="uv"),
    ],
)
def test_backend(name: str, module: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, module, flit_core.buildapi)
    assert getattr(python_sbom_backend, name).build_editable is flit_core.buildapi.build_editable


@pytest.mark.usefixtures("enabled")
def test_in_tree_backend(pyproject: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pyproject.write_text("", encoding="utf-8")
    backend = python_sbom_backend.Backend("build_backend")
    monkeypatch.setitem(sys.modules, "build_backend", flit_core.buildapi)
    monkeypatch.delattr(flit_core.buildapi, "get_requires_for_build_wheel")
    assert backend.get_requires_for_build_wheel() == ["python-sbom>=0.6"]
    assert backend.build_editable is flit_core.buildapi.build_editable


def test_unknown_backend() -> None:
    assert not hasattr(python_sbom_backend, "unknown")


@pytest.fixture
def pyproject(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path / "pyproject.toml"


@pytest.mark.usefixtures("enabled")
@pytest.mark.parametrize("hook", ["get_requires_for_build_sdist", "get_requires_for_build_wheel"])
@pytest.mark.parametrize(
    ("config", "expected"),
    [
        pytest.param("", "python-sbom>=0.6", id="default"),
        pytest.param('version-specifier = "==0.6.0"', "python-sbom>=0.6,==0.6.0", id="pin"),
        pytest.param('version-specifier = ">=0.5,<0.8"', "python-sbom>=0.6,>=0.5,<0.8", id="range"),
    ],
)
def test_extra_requirements(hook: str, config: str, expected: str, mocker: MockerFixture, pyproject: Path) -> None:
    pyproject.write_text(f"[tool.python-sbom]\n{config}\n", encoding="utf-8")
    native = mocker.patch.object(flit_core.buildapi, hook, autospec=True, return_value=["example"])
    settings = {"features": ["first", "second"]}
    assert getattr(python_sbom_backend.flit, hook)(config_settings=settings) == ["example", expected]
    native.assert_called_once_with(settings)


@pytest.mark.usefixtures("enabled")
@pytest.mark.parametrize("value", ["1", '""', '''"==0.6; python_version < '3'"'''])
def test_invalid_specifier(value: str, pyproject: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pyproject.write_text(f"[tool.python-sbom]\nversion-specifier = {value}\n", encoding="utf-8")
    monkeypatch.delattr(flit_core.buildapi, "get_requires_for_build_wheel")
    with pytest.raises(ValueError, match="version-specifier must be a version constraint"):
        python_sbom_backend.flit.get_requires_for_build_wheel()


@pytest.mark.usefixtures("enabled")
def test_missing_requirements_hook(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delattr(flit_core.buildapi, "get_requires_for_build_wheel")
    monkeypatch.setenv("PYTHON_SBOM_DISABLE", "0")
    assert python_sbom_backend.flit.get_requires_for_build_wheel() == ["python-sbom>=0.6"]


@pytest.mark.usefixtures("enabled")
def test_missing_metadata_hook(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delattr(flit_core.buildapi, "prepare_metadata_for_build_wheel")
    assert not hasattr(python_sbom_backend.flit, "prepare_metadata_for_build_wheel")


@pytest.mark.usefixtures("enabled")
@pytest.mark.parametrize(
    "hook",
    ["get_requires_for_build_editable", "prepare_metadata_for_build_wheel", "prepare_metadata_for_build_editable"],
)
def test_native_hook(hook: str) -> None:
    assert getattr(python_sbom_backend.flit, hook) is getattr(flit_core.buildapi, hook)


@pytest.fixture(params=[pytest.param((10, "0"), id="older-python"), pytest.param((11, "1"), id="disabled")])
def disabled(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    minor, disable = request.param
    monkeypatch.setattr(sys, "version_info", (3, minor))
    monkeypatch.setenv("PYTHON_SBOM_DISABLE", disable)


@pytest.mark.usefixtures("disabled")
@pytest.mark.parametrize("hook", ["build_sdist", "build_wheel"])
def test_native_build(hook: str) -> None:
    assert getattr(python_sbom_backend.flit, hook) is getattr(flit_core.buildapi, hook)


@pytest.mark.usefixtures("disabled")
def test_native_requirements(mocker: MockerFixture, pyproject: Path) -> None:
    pyproject.write_text('[tool.python-sbom]\nversion-specifier = "==0.5.0"\n', encoding="utf-8")
    mocker.patch.object(flit_core.buildapi, "get_requires_for_build_sdist", autospec=True, return_value=["example"])
    assert python_sbom_backend.flit.get_requires_for_build_sdist() == ["example"]


@pytest.mark.usefixtures("enabled")
@pytest.mark.parametrize("hook", ["build_sdist", "build_wheel"])
def test_wrapped_build(hook: str, monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture) -> None:
    def wrap(native: ModuleType) -> None: ...

    wrapped = mocker.create_autospec(flit_core.buildapi)
    wrapper = mocker.create_autospec(wrap, return_value=wrapped)
    monkeypatch.setitem(sys.modules, "python_sbom.backend", SimpleNamespace(wrap=wrapper))
    assert getattr(python_sbom_backend.flit, hook) is getattr(wrapped, hook)
    wrapper.assert_called_once_with(flit_core.buildapi)


def test_no_runtime_dependencies() -> None:
    assert not requires("python-sbom-backend")
