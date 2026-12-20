# Internals of the Read Distribution

The modules below are private to the distribution `anagraphe-read`. Their names and contents can change without a change of its version; a consumer imports `anagraphe_read` alone. Their entries are left out of the index, so that a reference to a public name resolves to the interface.

## Composition of the Read Side

```{eval-rst}
.. automodule:: anagraphe_read._repository
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._configuration
   :no-index:
   :members:
   :undoc-members:
   :show-inheritance:
```

## Core of the Read Side

```{eval-rst}
.. automodule:: anagraphe_read._core.configuration
   :no-index:
   :members:
   :undoc-members:
   :show-inheritance:

.. automodule:: anagraphe_read._core.filters
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.conditions
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.exclusions
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.metadata
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.links
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.regions
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.paths
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._references.model
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._references.syntaxes
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._references.conventions
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._references.resolution
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._references.configuration
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._references.pointers
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.issues
   :no-index:
   :members:
   :undoc-members:
   :show-inheritance:

.. automodule:: anagraphe_read._core.files
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.anchors
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.json_text
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.schemas
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.published
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._core.git_state
   :no-index:
   :members:
   :undoc-members:
```

## Bindings

```{eval-rst}
.. automodule:: anagraphe_read._bindings.configuration
   :no-index:
   :members:
   :undoc-members:
   :show-inheritance:

.. automodule:: anagraphe_read._bindings.model
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._bindings.contract
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._bindings.resolution
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._bindings.schemas
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._bindings.kinds
   :no-index:
   :members:
   :undoc-members:
```

## Targets

```{eval-rst}
.. automodule:: anagraphe_read._targets.configuration
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.model
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.identity
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.records
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.declarations
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.verification
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.walk
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.field_paths
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.read_sides
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.resource
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.specification
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.kinds
   :no-index:
   :members:
   :undoc-members:
```

## Records

```{eval-rst}
.. automodule:: anagraphe_read._targets.registry.configuration
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._targets.registry.contract
   :no-index:
   :members:
   :undoc-members:
```

## Resolution

```{eval-rst}
.. automodule:: anagraphe_read._resolution.resolver
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._resolution.context
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._resolution.provider
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._resolution.git
   :no-index:
   :members:
   :undoc-members:

.. automodule:: anagraphe_read._resolution.configuration
   :no-index:
   :members:
   :undoc-members:
```
