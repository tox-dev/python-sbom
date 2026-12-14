<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/_static/logo-horizontal-dark.svg">
  <img alt="python-sbom" src="docs/_static/logo-horizontal-light.svg" width="480">
</picture>

# python-sbom

[![PyPI](https://img.shields.io/pypi/v/python-sbom?style=flat-square)](https://pypi.org/project/python-sbom/)
[![Supported Python versions](https://img.shields.io/pypi/pyversions/python-sbom.svg)](https://pypi.org/project/python-sbom/)
[![check](https://github.com/tox-dev/python-sbom/actions/workflows/check.yaml/badge.svg)](https://github.com/tox-dev/python-sbom/actions/workflows/check.yaml)
[![Documentation Status](https://readthedocs.org/projects/python-sbom/badge/?version=latest)](https://python-sbom.readthedocs.io/en/latest/?badge=latest)
[![Downloads](https://static.pepy.tech/badge/python-sbom/month)](https://pepy.tech/project/python-sbom)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/tox-dev/python-sbom/badge)](https://scorecard.dev/viewer/?uri=github.com/tox-dev/python-sbom)

Software bills of materials (SBOMs) for Python distributions. python-sbom writes a [CycloneDX](https://cyclonedx.org/)
SBOM into every [wheel](https://packaging.python.org/en/latest/specifications/binary-distribution-format/) you build,
where [PEP 770](https://peps.python.org/pep-0770/) (a Python Enhancement Proposal) tells installers to keep it. The SBOM
records your project, the runtime dependencies it declares, any wheels it bundles, and the build toolchain, and a
rebuild with the same inputs reproduces it byte for byte.

## Use

To add SBOMs to a project, use `python-sbom-backend` (unreleased). Keep your build tools in `[build-system].requires`
and pick your backend's [alias](https://python-sbom.readthedocs.io/en/latest/reference/backends.html). This example
wraps hatchling.

```toml
[build-system]
build-backend = "python_sbom_backend:hatchling"
requires = ["python-sbom-backend>=0.1", "hatchling>=1.28"]
```

The wrapper runs on Python 3.9+ and has no runtime dependencies. On Python 3.11+ it asks the build frontend to install
`python-sbom>=0.6` for wheel and source distribution builds. Set `PYTHON_SBOM_DISABLE=1` to skip that requirement and
build without python-sbom, as on Python 3.9 and 3.10.

Existing integrations still work. The native plugins keep your original `build-backend`. Both the plugins and
`python_sbom.backend` require python-sbom even when you disable generation.

| Backend                                                                                               | Add to `[build-system].requires` | Turn it on                                                                                                |
| ----------------------------------------------------------------------------------------------------- | -------------------------------- | --------------------------------------------------------------------------------------------------------- |
| [hatchling](https://hatch.pypa.io/latest/)                                                            | `python-sbom[hatch]`             | `[tool.hatch.build.hooks.python-sbom]`                                                                    |
| [pdm-backend](https://backend.pdm-project.org/)                                                       | `python-sbom[pdm]`               | `[tool.python-sbom]`                                                                                      |
| [setuptools](https://setuptools.pypa.io/)                                                             | `python-sbom[setuptools]`        | `[tool.python-sbom]`                                                                                      |
| [Any other backend](https://python-sbom.readthedocs.io/en/latest/how-to/backends/other-backends.html) | `python-sbom`                    | Set `build-backend = "python_sbom.backend"` and move the original `build-backend` to `[tool.python-sbom]` |

For a wheel built outside the build interface, such as with [`maturin build`](https://www.maturin.rs/), or renamed after
it by [`auditwheel repair`](https://github.com/pypa/auditwheel), embed the SBOM afterwards:

```console
python-sbom embed dist/*.whl
```

To convert and validate SBOMs in continuous integration (CI), install the command line in a tool environment of its own
with [pipx](https://pipx.pypa.io/) or [uv](https://docs.astral.sh/uv/):

```console
pipx install 'python-sbom[validate]'
python-sbom validate dist/
```

The [documentation](https://python-sbom.readthedocs.io) starts with a tutorial, then has a guide per backend, the
options and commands, and how the SBOM is built. It also covers describing a
[zipapp](https://docs.python.org/3/library/zipapp.html), adding project knowledge through a content provider, and
rendering an SBOM as [SPDX](https://spdx.dev/) (Software Package Data Exchange).

## License

python-sbom's own code is under the [MIT license](https://github.com/tox-dev/python-sbom/blob/main/LICENSE). The wheel
and source distribution also ship the schema files `python-sbom validate` checks documents against, unmodified from
[CycloneDX/specification](https://github.com/CycloneDX/specification), under the
[Apache-2.0 license](https://github.com/tox-dev/python-sbom/blob/main/src/python_sbom/_validate/schemas/LICENSE). The
package metadata covers both, so its license expression is `MIT AND Apache-2.0`.
