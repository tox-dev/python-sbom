#######################################
 Why each backend gets its integration
#######################################

The :term:`SBOM` describes the finished :term:`wheel`: its file name, its files with their hashes, and the environment
that built it. So it has to be written after the backend has written the wheel, inside the build, and every integration
is shaped by where a backend lets code run at that moment.

****************************************************
 Plugins where a backend has a hook after the build
****************************************************

Three backends let a plugin run once the artifact exists:

- hatchling_ calls a :term:`build hook`'s ``finalize`` with the wheel's path;
- `pdm-backend <https://backend.pdm-project.org/hooks/>`_ calls ``pdm_build_finalize`` with the artifact's path;
- `setuptools <https://setuptools.pypa.io/en/latest/userguide/extension.html>`_ lets a plugin replace the commands it
  runs, so python-sbom wraps ``bdist_wheel`` and ``sdist``.

A plugin keeps the project's ``build-backend`` as it is and sees the artifact the backend built. hatchling enables a
hook by its table. pdm-backend_ and setuptools_ run every plugin installed in the build environment, so python-sbom acts
only for a project with a ``[tool.python-sbom]`` table, and a package that merely has python-sbom installed nearby
builds as before.

********************
 Wrapping a backend
********************

meson-python_, maturin_, flit-core_ and uv_build_ have no plugin interface. poetry-core_'s build script runs before
packaging, and scikit-build-core_ has none that runs after the build either; its own documentation recommends `wrapping
the backend <https://scikit-build-core.readthedocs.io/en/latest/configuration/wrapping.html>`_. Static SBOM options,
such as hatchling's ``sbom-files`` or maturin's include list, add a file while the wheel is still being written, too
early for a document that lists the wheel's own hashes.

The :term:`PEP 517` and :term:`PEP 660` hooks give every backend a common interface. Both wrappers call the backend
the project names and add the SBOM to the wheel it returns. They run in the isolated environment the :term:`frontend
<build frontend>` made for the build, so the SBOM lists the build tools that ran.

The frontend installs everything in ``[build-system] requires`` before it imports the backend. By the time a plugin or
``python_sbom.backend`` can check ``PYTHON_SBOM_DISABLE``, the frontend has already installed python-sbom. The separate
``python-sbom-backend`` package can check first, then request python-sbom through ``get_requires_for_build_wheel`` or
``get_requires_for_build_sdist`` only when needed. :doc:`/reference/backends` lists the aliases it supports.

Both wrappers expose metadata and editable hooks only when the wrapped backend has them. For example, if a backend
lacks ``prepare_metadata_for_build_wheel``, the frontend can still build a wheel to read its metadata.

***********
 The sdist
***********

A wheel built from an :term:`sdist`, which is what ``python -m build`` and ``uv build`` do by default, is built outside
the git_ checkout, so it cannot ask git for its commit. Each integration therefore adds ``.python-sbom-revision``,
holding the commit, to the sdist of a clean checkout. The plugins add it while the backend writes the sdist; the wrapper
adds it to the finished archive, keeping the backend's own times so a reproducible sdist stays reproducible.

*********************************
 What still runs after the build
*********************************

Two things sit outside every backend:

- Tools that build without the build interface, such as ``maturin build`` in maturin-action_, never call a plugin or the
  wrapper.
- ``auditwheel repair`` and ``delocate`` run after the build and rename the wheel, so a document written during the
  build names a file that is never published.

``python-sbom embed`` covers both: it describes a finished wheel from the outside. It cannot see the build environment,
so it records the one it runs in, or the one ``--build-env`` names; :doc:`/how-to/built-elsewhere` shows how to make
that the real one.
