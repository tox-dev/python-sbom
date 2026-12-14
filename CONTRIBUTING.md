# Contributing

Open a [GitHub issue](https://github.com/tox-dev/python-sbom/issues) for a bug or feature request. For a security
report, use the [private reporting process](.github/SECURITY.md). Submit code and documentation changes in a pull
request against `main`. The [contributor guide](https://python-sbom.readthedocs.io/en/latest/contributing.html)
describes the build guarantees and changelog requirements.

## Tests

Add a test for every new feature and bug fix. A change without a test needs a reason in the pull request description.

Run `tox r -e 3.14` for the main test suite, `tox r -m examples` for the backend integrations, and `tox r -e fix,type`
for formatting, linting, and type checks. CI runs these checks on pull requests. On Linux x86-64, `tox r -e fuzz` checks
generated CycloneDX links against the IRI format using Atheris on CPython 3.13.

## Releases

Run **Prepare release** for `python-sbom`. It creates a numeric tag such as `0.6.0`. The backend has its own version and
release schedule. Publish `python-sbom` 0.6.0 or later before tagging the first backend release. Enabled builds request
that version from the package index.

Before the first backend release, configure a [PyPI trusted publisher](https://docs.pypi.org/trusted-publishers/) for
`python-sbom-backend` with repository `tox-dev/python-sbom`, workflow `release-backend.yaml` and environment
`release-backend`. Restrict that GitHub environment to tags matching `python-sbom-backend/*`.

To release `python-sbom-backend`, update its project version in a pull request. Once it lands, tag the merged commit
with the same version. For example, for version `0.1.0`, run these commands on an up-to-date `main` branch.

```console
git tag python-sbom-backend/0.1.0
git push origin python-sbom-backend/0.1.0
```
