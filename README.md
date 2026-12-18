# PyCAS-SSO

[![PyPI](https://img.shields.io/badge/PyPI-pycas--sso-blue)](https://pypi.org/project/pycas-sso/)
[![Python Version](https://img.shields.io/badge/Python->=3.11-yellowgreen)](https://www.python.org/downloads/)
[![License: BSD-3-Clause](https://img.shields.io/badge/license-BSD--3--Clause-orange.svg)](https://opensource.org/license/bsd-3-clause)
[![tests](https://github.com/unguestapp/pycas-sso/actions/workflows/tests.yml/badge.svg)](https://github.com/unguestapp/pycas-sso/actions/workflows/tests.yml)
![coverage](https://img.shields.io/badge/Coverage-94%25-lightgrey)

PyCAS-SSO is a Python client for the CAS protocol (Central Authentication Service), compatible with multiple HTTP clients with asynchronous support.

## 🎯 Features

- **Client for CAS Protocol** : Implementation of the CAS protocol (1.0, 2.0 and 3.0).
- **Ticket validation** : Support Ticket validation using CAS protocol.
- **User Attributes** : Extract user attribute from CAS response.
- **Multi-HTTP Clients** : Support for `requests`, `httpx`, `httpx2` and `aiohttp`.
- **Async/Await** : Optional support for asynchronous programming.
- **Works with popular frameworks** : Support for Django, DRF, Flask and FastAPI.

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
```

```bash
# With aiohttp library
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

Full documentation is available at [https://pycas-sso.readthedocs.io/](https://pycas-sso.readthedocs.io/en/latest/).

### Contributing

If you want to contribute to the documentation, clone the repo. Then install required packages from `docs/requirements.txt`.

```bash
pip install -r docs/requirements.txt
```

## 🐍 Django Integration

The fastest way to integrate CAS authentication in your Django application is by using the `pycas_sso.apps.django` integration.

### 1. Setup

In your Django `settings.py` file:

- Add `pycas_sso.apps.django` to `INSTALLED_APPS` before your application and add `pycas_sso.apps.django.backend.CASAuthenticationBackend` to the `AUTHENTICATION_BACKENDS` list:

```python
INSTALLED_APPS = [
    ...
    'pycas_sso.apps.django',
    'your_app'
]
```

```python
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'pycas_sso.apps.django.backend.CASAuthenticationBackend'
]
```

- Configure the following options:

```python
# CAS provider URL
CAS_ENDPOINT = "https://cas.local/protocol/cas"

# FQDN of the login view from your application
CAS_SERVICE_URL = "https://myapp.local/login"

# FQDN of the page where user will be redirected after logged to CAS.
CAS_LOGIN_URL = "https://myapp.local/login"

# URI to redirect user if authentication fail
CAS_ERROR_REDIRECT_URL = "/login/error"

# Map user CAS attributes to User instance.
# Value must be a dict[str,str] where key is the attribute from User model and
# value is the CAS attribute name.
CAS_MAP_USERDATA = { "email": "mail", "last_name": "sn", "first_name": "givenName" }

# Create and add user to the application
CAS_CREATE_USER = True

# Update User attribute on the application after the User logged in with CAS.
CAS_UPDATE_USER = True
```

### 2. Declare Views

Edit your `urls.py` file to include the login and logout views:

```python
from pycas_sso.apps.django.views import CASLoginView, CASLogoutView

urlpatterns = [
    ...
    path('login', CASLoginView.as_view(), name='login'),
    path('logout', CASLogoutView.as_view(), name='logout'),
]
```

*If you use `ASGI`, use `CASLoginViewAsync` and `CASLogoutViewAsync` instead.*

### 3. Login and Logout

To have users log in, redirect them to the login page:

```html
<p>You are not connected, please <a href="{% url 'login' %}">log in</a> first.</p>
```

You can also set `LOGIN_URL = CAS_LOGIN_SERVICE` in `settings.py` so views protected by the `@login_required` redirect automatically to the CAS login page.

To log out users, redirect them to the logout page:

```html
<p>Hello, <b>{{ user.username }}</b>. [<a href="{% url 'logout' %}">Log out</a>]</p>
```

### 4. Error Display

If an error occurs during authentication, it is stored in the sessions using Django's `messages` module. You can display it in your templates:

```html
<ul style="text-align: center;">
    {% for message in messages %}
        <li style="color: red;">{{ message }}</li>
    {% endfor %}
</ul>
```

You can customize the error message using the `CAS_ERROR_MSG` parameter.

## 🧪 Testing & Development

First install packages required for testing:

```bash
pip install pycas-sso[dev]
```

Then run the test suite with coverage:

```bash
pytest -vv
```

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
