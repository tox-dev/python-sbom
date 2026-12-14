from __future__ import annotations

import sys
from importlib.metadata import requires
from types import SimpleNamespace
from typing import TYPE_CHECKING

import flit_core.buildapi
import pytest

import python_sbom_backend

if TYPE_CHECKING:
    from types import ModuleType

    from pytest_mock import MockerFixture


@pytest.fixture
def enabled(monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_unknown_backend() -> None:
    assert not hasattr(python_sbom_backend, "unknown")


@pytest.mark.usefixtures("enabled")
@pytest.mark.parametrize("hook", ["get_requires_for_build_sdist", "get_requires_for_build_wheel"])
def test_extra_requirements(hook: str, mocker: MockerFixture) -> None:
    native = mocker.patch.object(flit_core.buildapi, hook, autospec=True, return_value=["example"])
    settings = {"features": ["first", "second"]}
    assert getattr(python_sbom_backend.flit, hook)(config_settings=settings) == ["example", "python-sbom>=0.6"]
    native.assert_called_once_with(settings)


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
def test_native_requirements(mocker: MockerFixture) -> None:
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
