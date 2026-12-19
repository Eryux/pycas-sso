# Configuration

FastAPI configuration uses `CASSettings`, a [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) model defined in `pycas_sso.apps.fastapi.config`. It automatically reads environment variables and `.env` files (UTF-8, ignoring extra keys).

## Setup Example

```python
from fastapi import FastAPI
from pycas_sso.apps.fastapi import CASSettings, setup_pycas

app = FastAPI()

settings = CASSettings(
    cas_endpoint="https://cas.example.com/protocol/cas",
    cas_service_url="https://app.example.com/auth/redirect",
    cas_login_url="https://app.example.com/auth/redirect",
    cas_proxy_callback_url="https://app.example.com/auth/callback",
)

setup_pycas(app, settings=settings)
```

Or define the same values in a `.env` file and call `setup_pycas(app)`:

```
CAS_ENDPOINT=https://cas.example.com/protocol/cas
CAS_SERVICE_URL=https://app.example.com/auth/redirect
CAS_LOGIN_URL=https://app.example.com/auth/redirect
CAS_LOGOUT_REDIRECT_URL=https://app.example.com/
```

## Accessing Settings in Routes

Call `get_settings(request)` directly or inject it with `Depends`:

```python
from typing import Annotated
from fastapi import Depends, Request
from pycas_sso.apps.fastapi import CASSettings, get_settings


@app.get("/direct")
async def direct_access(request: Request):
    settings = get_settings(request)
    return {"cas_endpoint": settings.cas_endpoint}


@app.get("/dependency")
async def via_dependency(settings: Annotated[CASSettings, Depends(get_settings)]):
    return {"cas_endpoint": settings.cas_endpoint}
```

---

## Settings Reference

### Required Settings

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `cas_endpoint` | `str` | `""` | Base URL of your CAS server. |
| `cas_service_url` | `str` | `""` | Service URL authorized on the CAS server. |
| `cas_login_url` | `str` | `""` | Callback URL where CAS redirects after login with `?ticket=...`. |

### HTTP Client & Protocol

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `cas_client_http_lib` | `str` | `"httpx2"` | Async HTTP backend (`"httpx2"`, `"httpx"`, or `"default"`). |
| `cas_client_kwargs` | `dict[str, Any]` | `{}` | Extra keyword arguments forwarded to the HTTP client. |
| `cas_version` | `int` | `2` | CAS protocol version (`1`, `2`, or `3`). SAML is not supported. |

### Redirects

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `cas_redirect_field` | `str` | `"next"` | Query parameter holding the post-login redirect target. |
| `cas_logout_redirect_url` | `str` | `""` | URL passed as `service` when redirecting to CAS logout. |

### Proxy (Service-to-Service)

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `cas_proxy_callback_url` | `str \| None` | `None` | HTTPS callback URL where CAS sends PGTs. Leave `None` to disable PGT requests. |
| `cas_proxy_ticket_header` | `str` | `"X-CAS-Ticket"` | HTTP header read by `CASProxyAuthentication`. |
| `cas_allowed_proxies` | `list[str]` | `[]` | Allowed proxy callback URLs when validating incoming `PT-` proxy tickets. |
