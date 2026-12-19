#!/usr/bin/env bash
set -euo pipefail

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir "$work/greet"
touch "$work/greet/greet.py"
cat > "$work/greet/pyproject.toml" <<'TOML'
[build-system]
requires = ["flit-core>=3.12", "python-sbom-backend"]
build-backend = "python_sbom_backend:flit"

[project]
name = "greet"
version = "1.0"
description = "says hello"

[tool.python-sbom]
version-specifier = "==0.6.0"
TOML

echo "uv-build<0" > "$work/source.txt"
uv build --force-pep517 --no-binary -b "$work/source.txt" --out-dir "$work" python-sbom-backend
tar -tzf "$work"/python_sbom_backend-*.tar.gz | grep -F '/tests/test_backend.py'
printf 'python-sbom-backend @ file://%s\n' "$work"/python_sbom_backend-*.whl > "$work/backend.txt"
echo "python-sbom<0" > "$work/disabled.txt"
PYTHON_SBOM_DISABLE=1 uv build --wheel -b "$work/backend.txt" -b "$work/disabled.txt" \
    --out-dir "$work/plain" "$work/greet"
unzip -Z1 "$work"/plain/*.whl > "$work/files"
if grep '/sboms/' "$work/files"; then
    exit 1
fi

SETUPTOOLS_SCM_PRETEND_VERSION=0.6.0 uv build --wheel --out-dir "$work"
printf 'python-sbom @ file://%s\n' "$work"/python_sbom-*.whl >> "$work/backend.txt"
uv build --wheel -b "$work/backend.txt" --out-dir "$work/enabled" "$work/greet"
unzip -p "$work"/enabled/*.whl greet-1.0.dist-info/sboms/greet.cdx.json | jq -e '.bomFormat == "CycloneDX"'

# Older setuptools loads the plugin but leaves bdist_wheel to the wheel package.
sed -i 's/flit-core>=3.12/setuptools==69.5.1", "wheel==0.45.1/;s/:flit/:setuptools/' "$work/greet/pyproject.toml"
uv build --wheel -b "$work/backend.txt" --out-dir "$work/legacy" "$work/greet"
unzip -p "$work"/legacy/*.whl greet-1.0.dist-info/sboms/greet.cdx.json | jq -e '.bomFormat == "CycloneDX"'
