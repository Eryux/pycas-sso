# Configuration

All Flask configuration options supported by `pycas_sso.apps.flask` are listed below with the exact defaults defined in `pycas_sso/apps/flask/config.py`.

## Required Settings

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_ENDPOINT` | `str` | *(required)* | Base URL of your CAS server (e.g. `"https://cas.example.com/protocol/cas"`). |
| `CAS_SERVICE_URL` | `str` | *(required)* | Service URL authorized on the CAS server. |
| `CAS_LOGIN_URL` | `str` | *(required)* | Callback URL where CAS redirects after login with `?ticket=...`. |

## HTTP Client & Protocol

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_CLIENT_HTTPLIB` | `str` | `"default"` | HTTP backend (`"default"`, `"httpx"`, `"httpx2"`, `"requests"`). |
| `CAS_CLIENT_KWARGS` | `dict[str, Any]` | `{}` | Extra keyword arguments forwarded to the HTTP client (e.g. timeouts, SSL options). |
| `CAS_VERSION` | `int` | `2` | CAS protocol version (`1`, `2`, or `3`). SAML is not supported in this Flask integration. |

## Callbacks

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_VALIDATE_FUNC` | `list[Callable]` | `[]` | List of functions `(CASServiceValidateData) -> bool` used to accept or reject a CAS user. |
| `CAS_LOGIN_CALLBACK` | `Callable \| None` | `None` | Function `(CASServiceValidateData) -> None` called to log the user into your app. |
| `CAS_LOGOUT_CALLBACK` | `Callable \| None` | `None` | Function `() -> None` called before redirecting to CAS logout. |
| `CAS_PROXY_CALLBACK` | `Callable \| None` | `None` | Function `(pgt_iou: str, pgt_id: str) -> None` called by `auth:cas.proxy_callback`. |

## Redirects & Errors

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_REDIRECT_FIELD` | `str` | `"next"` | Query parameter holding the post-login redirect target. |
| `CAS_LOGIN_REDIRECT_URL` | `str` | `"/"` | Flask endpoint name passed to `url_for()` when no `next` URL is provided. |
| `CAS_LOGOUT_REDIRECT_URL` | `str` | `"/"` | URL passed as `service` when redirecting to CAS logout. |
| `CAS_ERROR_REDIRECT_URL` | `str` | `"/"` | Flask endpoint name passed to `url_for()` when authentication fails. |
| `CAS_ERROR_MSG` | `str` | `"Your account does not exist or is not authorized to log in."` | Message flashed (or returned on proxy 403) when authentication fails. |

## Proxy (Service-to-Service)

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_PROXY_CALLBACK_URL` | `str \| None` | `None` | HTTPS callback URL where CAS sends PGTs. Leave `None` to disable PGT requests. |
| `CAS_PROXY_TICKET_HEADER` | `str` | `"X-CAS-Ticket"` | HTTP header read by `@proxy_ticket_required`. |
| `CAS_ALLOWED_PROXIES` | `list[str]` | `[]` | Allowed proxy callback URLs when validating incoming `PT-` proxy tickets. |
