# PyCAS-SSO

[![PyPI](https://img.shields.io/badge/PyPI-pycas--sso-blue)](https://pypi.org/project/pycas-sso/)
[![Python Version](https://img.shields.io/badge/Python->=3.11-yellowgreen)](https://www.python.org/downloads/)
[![License: BSD-3-Clause](https://img.shields.io/badge/license-BSD--3--Clause-orange.svg)](https://opensource.org/license/bsd-3-clause)
[![tests](https://github.com/unguestapp/pycas-sso/actions/workflows/tests.yml/badge.svg)](https://github.com/unguestapp/pycas-sso/actions/workflows/tests.yml)

**PyCAS-SSO** is a Python client for the **CAS (Central Authentication Service)** protocol. It supports both synchronous and asynchronous code, works with multiple HTTP libraries, and includes ready-to-use integrations for popular web frameworks.

## 🎯 Features

- **CAS Protocol Support**: Works with CAS 1.0, 2.0, 3.0, and SAML validation.
- **Ticket Validation & User Attributes**: Validates service and proxy tickets and parses user attributes returned by CAS.
- **Flexible HTTP Backends**: Choose `httpx`, `httpx2`, `requests`, or `aiohttp`.
- **Sync & Async APIs**: Use blocking calls or `async`/`await` with the same client interface.
- **Framework Integrations**: Built-in helpers for Django, Django REST Framework (DRF), Flask, and FastAPI.

## 📦 Installation

### Requirements

- Python 3.11 or newer

### Basic Installation

```bash
pip install pycas-sso[httpx]
```

### Installation with alternative HTTP library

```bash
# With requests library
pip install pycas-sso[requests]

# - or with httpx2 -
pip install pycas-sso[httpx2]

# - or with aiohttp -
pip install pycas-sso[aiohttp]
```

## 🔧 Supported HTTP Clients

|   Client   | Synchronous | Asynchronous |           Installation            |
|------------|-------------|--------------|-----------------------------------|
| `requests` | ✅         | ❌           | `pip install pycas-sso[requests]` |
| `httpx`    | ✅         | ✅           | `pip install pycas-sso[httpx]`    |
| `httpx2`   | ✅         | ✅           | `pip install pycas-sso[httpx2]`   |
| `aiohttp`  | ❌         | ✅           | `pip install pycas-sso[aiohttp]`  |

The library will automatically detect the available client if you don't specify one.

## 🚀 Quick Start

### Basic Usage (Synchronous)

```python
from pycas_sso import CASClient

# Create a CAS client
with CASClient.create(
    'https://cas.example.com',
    'https://myapp.example.com',
    'https://myapp.example.com/login',
    http_lib='requests'
) as client:

    # Validate a CAS ticket
    try:
        user_info = client.service_validate('ST-123456-abcdef')
        print(f"Authenticated user: {user_info}")
    except Exception as e:
        print(f"Validation error: {e}")
```

### Asynchronous Usage

```python
import asyncio
from pycas_sso import CASClient

async def main():
    # Create an asynchronous CAS client
    async with CASClient.create(
        'https://cas.example.com',
        'https://myapp.example.com',
        'https://myapp.example.com/login',
        http_lib='httpx'  # or 'aiohttp'
    ) as client:
    
        # Validate a ticket asynchronously
        try:
            user_info = await client.aservice_validate('ST-123456-abcdef')
            print(f"Authenticated user: {user_info}")
        except Exception as e:
            print(f"Validation error: {e}")

# Run
asyncio.run(main())
```

## 📚 Documentation

- [Quickstart](docs/source/quickstart.md)
- [Django / Django REST Framework](docs/source/django/index.md)
- [Flask](docs/source/flask/index.md)
- [FastAPI](docs/source/fastapi/index.md)
- [Full class and method reference](docs/source/api/index.md)

Full documentation is available at [https://pycas-sso.readthedocs.io/](https://pycas-sso.readthedocs.io/en/latest/).

### Contributing

If you want to contribute to the documentation, clone the repo. Then install required packages from `docs/requirements.txt`.

```bash
pip install -r docs/requirements.txt
```

## 🧪 Testing & Development

First install packages required for testing:

```bash
pip install pycas-sso[dev]
```

Then run the test suite with coverage:

```bash
pytest -vv
```

*Note: Application integrations are not currently covered by the tests.*

## 📝 License

This project is licensed under BSD-3-Clause or later. See [LICENSE](https://github.com/unguestapp/pycas-sso/blob/main/LICENSE) for more details.

## 👤 Author

- **C. Nicolas** - [GitHub](https://github.com/eryux)

## 🤝 Contributing

Contributions are welcome! Please refer to [CONTRIBUTING.md](https://github.com/unguestapp/pycas-sso/blob/main/CONTRIBUTING.md) for guidelines.

## 📋 Changelog

See [CHANGELOG.md](https://github.com/unguestapp/pycas-sso/blob/main/CHANGELOG.md) for the history of changes.

## 📖 Resources

- [CAS Protocol Documentation](https://apereo.github.io/cas/7.3.x/protocol/Protocol-Overview.html)
- [Apereo CAS](https://www.apereo.org/projects/cas)

---

**Note** : This library implements the CAS protocol (Central Authentication Service) for client authentication with Apereo CAS servers and other compatible implementations.
