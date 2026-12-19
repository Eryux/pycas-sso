# PyCAS-SSO

[![GitHub](https://img.shields.io/badge/github-pycas--sso-blue?logo=github)](https://github.com/unguestapp/pycas-sso)
[![PyPI](https://img.shields.io/badge/PyPI-pycas--sso-blue)](https://pypi.org/project/pycas-sso/)
[![Python Version](https://img.shields.io/badge/Python->=3.11-yellowgreen)](https://www.python.org/downloads/)
[![License: BSD-3-Clause](https://img.shields.io/badge/license-BSD--3--Clause-orange.svg)](https://opensource.org/license/bsd-3-clause)

**PyCAS-SSO** is a Python client for the **CAS (Central Authentication Service)** protocol. It supports both synchronous and asynchronous code, works with multiple HTTP libraries, and includes ready-to-use integrations for popular web frameworks.

---

## Features

- **CAS Protocol Support**: Works with CAS 1.0, 2.0, 3.0, and SAML validation.
- **Ticket Validation & User Attributes**: Validates service and proxy tickets and parses user attributes returned by CAS.
- **Flexible HTTP Backends**: Choose `httpx`, `httpx2`, `requests`, or `aiohttp`.
- **Sync & Async APIs**: Use blocking calls or `async`/`await` with the same client interface.
- **Framework Integrations**: Built-in helpers for Django, Django REST Framework (DRF), Flask, and FastAPI.

---

## Supported HTTP Clients

|   Client   | Synchronous | Asynchronous |           Installation            |
|------------|-------------|--------------|-----------------------------------|
| `requests` | ✅         | ❌           | `pip install pycas-sso[requests]` |
| `httpx`    | ✅         | ✅           | `pip install pycas-sso[httpx]`    |
| `httpx2`   | ✅         | ✅           | `pip install pycas-sso[httpx2]`   |
| `aiohttp`  | ❌         | ✅           | `pip install pycas-sso[aiohttp]`  |

The library will automatically detect the available client if you don't specify one.

---

## Choose Your Guide

- Standalone Python script or custom app: [](quickstart)
- Django / Django REST Framework: [](django/index)
- Flask: [](flask/index)
- FastAPI: [](fastapi/index)
- Full class and method reference: [](api/index)

---

## Table of Contents

```{toctree}
:maxdepth: 1

quickstart
django/index
flask/index
fastapi/index
api/index
changelog
contributing

GitHub <https://github.com/unguestapp/pycas-sso>
PyPI <https://pypi.org/project/pycas-sso/>
```

---

## License

PyCAS-SSO is distributed under the **BSD-3-Clause** license.

## Resources

- [PyCAS-SSO on GitHub](https://github.com/unguestapp/pycas-sso)
- [CAS Protocol Documentation](https://apereo.github.io/cas/7.3.x/protocol/Protocol-Overview.html)
- [Apereo CAS](https://www.apereo.org/projects/cas)
