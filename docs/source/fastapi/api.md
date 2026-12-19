# API Reference

Reference documentation for the `pycas_sso.apps.fastapi` modules.

## Setup

Public package exports including `setup_pycas()`, `CASSettings`, and `get_settings()`.

```{eval-rst}
.. automodule:: pycas_sso.apps.fastapi
   :members:
   :show-inheritance:
```

## Configuration

Pydantic settings model and request state helper.

```{eval-rst}
.. automodule:: pycas_sso.apps.fastapi.config
   :members:
   :show-inheritance:
```

## Dependencies

FastAPI security dependencies and the `CASAuthenticatedUser` model.

```{eval-rst}
.. automodule:: pycas_sso.apps.fastapi.deps
   :members:
   :show-inheritance:
```

## URLs

Async helpers for constructing CAS login and logout URLs.

```{eval-rst}
.. automodule:: pycas_sso.apps.fastapi.urls
   :members:
   :show-inheritance:
```

## Utilities

Helper for exchanging a PGT for a proxy ticket.

```{eval-rst}
.. automodule:: pycas_sso.apps.fastapi.utils
   :members:
   :show-inheritance:
```
