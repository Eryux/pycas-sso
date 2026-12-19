# API Reference

Reference documentation generated directly from the `pycas_sso` package docstrings.

```{eval-rst}
.. automodule:: pycas_sso
   :members:
   :show-inheritance:
```

## Client Factory

Use `CASClient.create()` as the entry point for instantiating a CAS client.

```{eval-rst}
.. automodule:: pycas_sso.cas
   :members:
   :show-inheritance:
```

## Base Client Interface

Abstract base class defining the shared sync and async CAS operations. Always instantiate clients through [](#pycas_sso.cas.CASClient.create) rather than using these classes directly.

```{eval-rst}
.. automodule:: pycas_sso.clients
   :members:
   :show-inheritance:

.. automodule:: pycas_sso.clients.core
   :members:
   :show-inheritance:
```

## HTTP Client Implementations

Library-specific transport classes selected by `CASClient.create(http_lib=...)`.

```{eval-rst}
.. autoclass:: pycas_sso.clients.httpx_core.CASClientBaseHTTPX

.. autoclass:: pycas_sso.clients.httpx.CASClient_Httpx

.. autoclass:: pycas_sso.clients.httpx2.CASClient_Httpx2

.. autoclass:: pycas_sso.clients.requests.CASClient_Requests

.. autoclass:: pycas_sso.clients.aiohttp.CASClient_AIOHttp
```

## Exceptions

Error code mappings and exceptions raised when CAS authentication or proxy requests fail.

```{eval-rst}
.. automodule:: pycas_sso.errors
   :members:
   :show-inheritance:
```

## Data Schemas

Dataclasses returned by login, ticket validation, proxy, and logout parsing methods.

```{eval-rst}
.. automodule:: pycas_sso.schemas
   :members:
   :show-inheritance:
```
