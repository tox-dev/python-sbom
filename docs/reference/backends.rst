####################
 Supported backends
####################

For new integrations we recommend ``python-sbom-backend`` (unreleased). The :term:`wrapper backend` runs on Python 3.9
or later and uses only the standard library. Keep your existing build requirements and add
``python-sbom-backend>=0.1``. Set ``build-backend`` to the alias for your :term:`build backend`.

.. code-block:: toml
    :caption: pyproject.toml

    [build-system]
    build-backend = "python_sbom_backend:hatchling"
    requires = ["python-sbom-backend>=0.1", "hatchling>=1.28"]

.. list-table::
    :header-rows: 1

    - - Keep in ``requires``
      - Original ``build-backend``
      - New ``build-backend``
    - - setuptools_
      - ``setuptools.build_meta``
      - ``python_sbom_backend:setuptools``
    - - hatchling_
      - ``hatchling.build``
      - ``python_sbom_backend:hatchling``
    - - pdm-backend_
      - ``pdm.backend``
      - ``python_sbom_backend:pdm``
    - - flit-core_
      - ``flit_core.buildapi``
      - ``python_sbom_backend:flit``
    - - poetry-core_
      - ``poetry.core.masonry.api``
      - ``python_sbom_backend:poetry``
    - - meson-python_
      - ``mesonpy``
      - ``python_sbom_backend:meson``
    - - uv-build
      - ``uv_build``
      - ``python_sbom_backend:uv``
    - - maturin_
      - ``maturin``
      - ``python_sbom_backend:maturin``
    - - scikit-build-core_
      - ``scikit_build_core.build``
      - ``python_sbom_backend:scikit_build``

We test the wrapper with pip_, uv_ and ``python -m build``. On Python 3.11 or later the wrapper asks
the :term:`build frontend` to install ``python-sbom>=0.6`` alongside the backend's own requirements for :term:`wheel`
and :term:`sdist` builds. Without build isolation, install those requirements yourself. The wrapper adds the
:term:`SBOM` to the finished wheel and records the source revision in an sdist built from a clean checkout. Your
backend handles metadata preparation and editable builds unchanged.

On Python 3.9 and 3.10 the wrapper delegates the build without requesting python-sbom or changing the artifacts.
To do the same on a newer Python, set ``PYTHON_SBOM_DISABLE=1`` before starting the frontend. This lets downstream
packagers build from source without installing python-sbom. The build interpreter determines whether to generate an
SBOM. For example, a Python 3.11 build can produce a wheel with an SBOM for Python 3.9.

.. code-block:: console

    $ PYTHON_SBOM_DISABLE=1 python -m build

Use :doc:`/how-to/built-elsewhere` if you use ``backend-path``, call a backend directly with a command such as
``maturin build``, or repair a wheel after the build.

*****************************
 Other ways to add an SBOM
*****************************

The native plugins keep the project's original ``build-backend``. The ``python_sbom.backend`` wrapper accepts a backend
without an alias. Both approaches put python-sbom in the static build requirements, so even a build with
``PYTHON_SBOM_DISABLE=1`` needs Python 3.11 or later and python-sbom.

To switch to an alias, replace the python-sbom requirement with ``python-sbom-backend>=0.1`` and remove any
``[tool.hatch.build.hooks.python-sbom]`` table or ``[tool.python-sbom] build-backend`` setting. Keep the other
:doc:`configuration` options, such as the supplier.

.. list-table::
    :header-rows: 1

    - - Backend
      - Integration
      - Turned on by
      - Install
      - Guide
    - - hatchling_
      - :term:`build hook`, ``hatch`` entry point group
      - ``[tool.hatch.build.hooks.python-sbom]``
      - ``python-sbom[hatch]``
      - :doc:`/how-to/backends/hatchling`
    - - pdm-backend_
      - build hook, ``pdm.build.hook`` entry point group
      - ``[tool.python-sbom]``
      - ``python-sbom[pdm]``
      - :doc:`/how-to/backends/pdm-backend`
    - - setuptools_
      - plugin, ``setuptools.finalize_distribution_options`` entry point group
      - ``[tool.python-sbom]``
      - ``python-sbom[setuptools]``
      - :doc:`/how-to/backends/setuptools`
    - - meson-python_, maturin_, scikit-build-core_, flit-core_, poetry-core_, uv_build_
      - ``python_sbom.backend``, which wraps the backend
      - ``[build-system] build-backend = 'python_sbom.backend'`` and ``[tool.python-sbom] build-backend``
      - ``python-sbom``
      - :doc:`/how-to/backends/meson-python`, :doc:`/how-to/backends/maturin`,
        :doc:`/how-to/backends/scikit-build-core`, :doc:`/how-to/backends/flit-core`,
        :doc:`/how-to/backends/poetry-core`, :doc:`/how-to/backends/uv-build`; any other:
        :doc:`/how-to/backends/other-backends`
    - - any, for a :term:`wheel` built outside the build interface or renamed after it
      - ``python-sbom embed``
      - running the command
      - ``python-sbom``
      - :doc:`/how-to/built-elsewhere`
