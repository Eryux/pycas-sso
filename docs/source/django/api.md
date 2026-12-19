# API Reference

Reference documentation for the `pycas_sso.apps.django` modules.

## Application Config

Django `AppConfig` declaration for `pycas_sso.apps.django`.

```{eval-rst}
.. automodule:: pycas_sso.apps.django.apps
   :members:
   :show-inheritance:
```

## Configuration

Default settings and the `get_from_settings()` helper.

```{eval-rst}
.. automodule:: pycas_sso.apps.django.config
   :members:
   :show-inheritance:
```

## Authentication Backend

Sync and async Django authentication backend for CAS service and proxy tickets.

```{eval-rst}
.. automodule:: pycas_sso.apps.django.backend
   :members:
   :show-inheritance:
```

## Middleware

Middleware that authenticates incoming requests carrying a CAS proxy ticket header.

```{eval-rst}
.. automodule:: pycas_sso.apps.django.middleware
   :members:
   :show-inheritance:
```

## Models

`CASUserProxy` model and manager for storing PGTs and requesting proxy tickets.

```{eval-rst}
.. automodule:: pycas_sso.apps.django.model
   :members:
   :show-inheritance:
```

## Views

Class-based sync and async views for CAS login, logout, and proxy callbacks.

```{eval-rst}
.. automodule:: pycas_sso.apps.django.views
   :members:
   :show-inheritance:
```
