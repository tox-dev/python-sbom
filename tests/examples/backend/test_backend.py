from __future__ import annotations

import os
import shutil
import tomllib
import zipfile
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path


def test_backend_embeds_once(project: Path, run_example: Callable[[str, Path], list[str]]) -> None:
    run_example("python -m build --wheel", project)
    (wheel,) = (project / "dist").glob("*.whl")
    assert run_example("python-sbom validate dist/", project) == [f"SBOM in {wheel.name} is valid"]
    assert (project / "generated").is_file()


def test_backend_disabled(
    project: Path, run_example: Callable[[str, Path], list[str]], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PYTHON_SBOM_DISABLE", "1")
    run_example("python -m build --wheel", project)
    (wheel,) = (project / "dist").glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        assert "greet-1.0.dist-info/sboms/greet.cdx.json" not in archive.namelist()
    assert not (project / "generated").exists()


@pytest.fixture
def project(examples: Path, tmp_path: Path) -> Path:
    example = os.environ["EXAMPLE_BACKEND"]
    directory = shutil.copytree(examples / example.replace("_", "-"), tmp_path / "greet")
    source = (pyproject := directory / "pyproject.toml").read_text(encoding="utf-8")
    build = tomllib.loads(source)["build-system"]
    requirements = [req for req in build["requires"] if not req.startswith("python-sbom")]
    requirements.append("python-sbom-backend")
    body = source[source.index("[project]") :]
    body = body.replace("[tool.hatch]\nbuild.hooks.python-sbom = {}\n\n", "")
    body = "\n".join(line for line in body.splitlines() if not line.startswith("build-backend = "))
    alias = {
        "flit_core": "flit",
        "meson_python": "meson",
        "pdm_backend": "pdm",
        "poetry_core": "poetry",
        "scikit_build_core": "scikit_build",
        "uv_build": "uv",
    }.get(example, example)
    pyproject.write_text(
        f'[build-system]\nbuild-backend = "python_sbom_backend:{alias}"\nrequires = {requirements!r}\n\n'
        f'{body}\ncontent-provider = "provider:Once"\n',
        encoding="utf-8",
    )
    # A second embed replaces the first SBOM, so counting wheel entries would miss a native hook running too.
    (directory / "provider.py").write_text(
        "from python_sbom import ContentProvider, Contributions, ProviderContext\n\n"
        "class Once(ContentProvider):\n"
        "    def contributions(self, context: ProviderContext) -> Contributions:\n"
        "        (context.root / 'generated').touch(exist_ok=False)\n"
        "        return super().contributions(context)\n",
        encoding="utf-8",
    )
    return directory
