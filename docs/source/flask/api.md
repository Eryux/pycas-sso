# API Reference

Reference documentation for the `pycas_sso.apps.flask` modules.

## Extension

Flask extension class that registers default settings, the authentication backend, and the CAS blueprint.

```{eval-rst}
.. automodule:: pycas_sso.apps.flask.extension
   :members:
   :show-inheritance:
```

## Configuration

Default Flask settings and the `get_setting()` helper.

```{eval-rst}
.. automodule:: pycas_sso.apps.flask.config
   :members:
   :show-inheritance:
```

## Authentication Backend

Backend responsible for validating service/proxy tickets and requesting proxy tickets.

```{eval-rst}
.. automodule:: pycas_sso.apps.flask.backend
   :members:
   :show-inheritance:
```

## Views

Blueprint routes for `/login`, `/logout`, and `/proxy/callback`.

```{eval-rst}
.. automodule:: pycas_sso.apps.flask.views
   :members:
   :show-inheritance:
```

## Utilities

`get_backend()` helper and `@proxy_ticket_required` decorator.

```{eval-rst}
.. automodule:: pycas_sso.apps.flask.utils
   :members:
   :show-inheritance:
```

## Exceptions

Flask integration exception classes.

```{eval-rst}
.. automodule:: pycas_sso.apps.flask.exceptions
   :members:
   :show-inheritance:
```
