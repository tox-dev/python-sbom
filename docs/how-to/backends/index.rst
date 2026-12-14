###############################
 Set it up for a build backend
###############################

For a new integration, start with :doc:`/reference/backends`. It lists the ``python-sbom-backend`` aliases and shows how
to let downstream builders opt out of installing python-sbom.

The guides below cover the native plugins and the ``python_sbom.backend`` wrapper. Each uses one of
:example:`the example projects <>` and shows the commands that build and check its :term:`wheel`.
:doc:`other-backends` covers a backend without a guide of its own.

.. toctree::
    :maxdepth: 1

    hatchling
    pdm-backend
    setuptools
    meson-python
    scikit-build-core
    maturin
    flit-core
    poetry-core
    uv-build
    other-backends
