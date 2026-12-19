# Quickstart

This guide shows how to install PyCAS-SSO and complete a basic CAS login and ticket validation flow in Python.

## Requirements

- Python **3.11** or newer.

## Installation

```{note}
Using a [Python virtual environment](https://docs.python.org/3/library/venv.html) is strongly recommended.
```

### From PyPI (recommended)

Install PyCAS-SSO with the HTTP client extra you want to use. `httpx` is a good default because it supports both sync and async code:

```bash
pip install "pycas-sso[httpx]"
```

### Supported HTTP Clients

| Client | Sync | Async | Install command |
| --- | :---: | :---: | --- |
| `httpx` | ✅ | ✅ | `pip install "pycas-sso[httpx]"` |
| `httpx2` | ✅ | ✅ | `pip install "pycas-sso[httpx2]"` |
| `requests` | ✅ | ❌ | `pip install "pycas-sso[requests]"` |
| `aiohttp` | ❌ | ✅ | `pip install "pycas-sso[aiohttp]"` |

### Manual Installation from GitHub

1. Download the latest release from [GitHub Releases](https://github.com/unguestapp/pycas-sso/releases).
2. Extract the archive and copy the `pycas_sso/` folder into your project.
3. Install core dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Install a supported HTTP client (for example `httpx`):

   ```bash
   pip install httpx
   ```

---

## How CAS Login Works

A typical CAS authentication flow has three steps:

1. **Redirect to CAS**: Send an unauthenticated user to your CAS server's login URL.
2. **Receive a ticket**: After signing in, CAS redirects the user back to your callback URL with a `?ticket=ST-...` query parameter.
3. **Validate the ticket**: Your server sends the ticket to CAS to verify it and retrieve the user's username and attributes.

To configure a client, you provide three URLs:

| Parameter | Purpose | Example |
| --- | --- | --- |
| `provider` | Base URL of your CAS server | `https://cas.example.com` |
| `service_url` | Your application's service URL (registered in CAS) | `https://app.example.com/` |
| `callback_url` | Where CAS redirects the user with `?ticket=...` | `https://app.example.com/login` |

---

## Basic Usage

### 1. Create a Client

Use the factory method [](#pycas_sso.cas.CASClient.create) as a context manager. It automatically picks an installed HTTP library, or you can specify one explicitly with `http_lib` (`"httpx"`, `"httpx2"`, `"requests"`, or `"aiohttp"`).

**Synchronous:**

```python
from pycas_sso.cas import CASClient

provider = "https://cas.example.com"
service_url = "https://app.example.com/"
callback_url = "https://app.example.com/login"

with CASClient.create(provider, service_url, callback_url) as client:
    # Use the client here
    pass
```

**Asynchronous:**

Pass `is_async=True` and use `async with`:

```python
import asyncio
from pycas_sso.cas import CASClient

provider = "https://cas.example.com"
service_url = "https://app.example.com/"
callback_url = "https://app.example.com/login"

async def main():
    async with CASClient.create(
        provider,
        service_url,
        callback_url,
        is_async=True,
    ) as client:
        # Use the async client here
        pass

if __name__ == "__main__":
    asyncio.run(main())
```

### 2. Build the Login URL

Redirect unauthenticated users to the URL returned by [](#pycas_sso.clients.core.CASClientBase.login_form_url):

```python
with CASClient.create(provider, service_url, callback_url) as client:
    login_url = client.login_form_url()
```

You can also pass `gateway=True`, `renew=True`, `use_post=True`, or `extra_params={"next": "/dashboard"}`.

### 3. Extract the Ticket from the Callback URL

Use [](#pycas_sso.clients.core.CASClientBase.ticket_from_url) to read the `ticket` query parameter from the URL CAS redirected the user to:

```python
returned_url = "https://app.example.com/login?ticket=ST-123456-789"

with CASClient.create(provider, service_url, callback_url) as client:
    ticket = client.ticket_from_url(returned_url)
    # ticket == "ST-123456-789"
```

### 4. Validate the Ticket

Call [](#pycas_sso.clients.core.CASClientBase.service_validate) (or its async counterpart `aservice_validate`) to verify the ticket and receive a `CASServiceValidateData` object containing `username`, `attrs`, and optionally `proxy_granting_ticket`.

**Synchronous:**

```python
from pycas_sso.cas import CASClient
from pycas_sso.errors import CASServiceAuthenticationFailure

ticket = "ST-123456-789"

with CASClient.create(provider, service_url, callback_url) as client:
    try:
        data = client.service_validate(ticket, version=2)
        print(f"Authenticated user: {data.username}")
        print(f"Attributes: {data.attrs}")
    except CASServiceAuthenticationFailure as err:
        print(f"Authentication failed: {err}")
```

**Asynchronous:**

```python
from pycas_sso.cas import CASClient
from pycas_sso.errors import CASServiceAuthenticationFailure

ticket = "ST-123456-789"

async with CASClient.create(
    provider,
    service_url,
    callback_url,
    is_async=True,
) as client:
    try:
        data = await client.aservice_validate(ticket, version=2)
        print(f"Authenticated user: {data.username}")
    except CASServiceAuthenticationFailure as err:
        print(f"Authentication failed: {err}")
```

```{tip}
Pass `version=2` (default) or `version=3` (integer) to choose between `/serviceValidate` and `/p3/serviceValidate`.
```

For other CAS validation modes, use:
- [](#pycas_sso.clients.core.CASClientBase.validate) / `avalidate` for CAS 1.0 validation.
- [](#pycas_sso.clients.core.CASClientBase.saml_validate) / `asaml_validate` for SAML validation.

---

## Next Steps

- Using a framework? Jump to [](django/index), [](flask/index), or [](fastapi/index).
- Need all methods and parameters? See the [](api/index).
- Want protocol details? Read the [Apereo CAS Protocol Documentation](https://apereo.github.io/cas/7.3.x/protocol/Protocol-Overview.html).
