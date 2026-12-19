# Configuration

All Django settings supported by `pycas_sso.apps.django` are listed below with the exact defaults defined in `pycas_sso/apps/django/config.py`.

## Required Settings

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_ENDPOINT` | `str` | *(required)* | Base URL of your CAS server (e.g. `"https://cas.example.com/protocol/cas"`). |
| `CAS_SERVICE_URL` | `str` | *(required)* | Service URL authorized on the CAS server. |
| `CAS_LOGIN_URL` | `str` | *(required)* | Callback URL where CAS redirects after login with `?ticket=...`. |

## HTTP Client & Protocol

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_CLIENT_HTTPLIB` | `str` | `"default"` | HTTP backend (`"default"`, `"httpx"`, `"httpx2"`, `"requests"`). Use `"httpx"` or `"httpx2"` for ASGI. |
| `CAS_CLIENT_KWARGS` | `dict[str, Any]` | `{}` | Extra keyword arguments forwarded to the HTTP client (e.g. timeouts, SSL options). |
| `CAS_VERSION` | `int` | `2` | CAS protocol version (`1`, `2`, or `3`). SAML is not supported in this Django integration. |

## User Creation & Mapping

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_CREATE_USER` | `bool` | `False` | Create a local Django user automatically if no matching user exists. |
| `CAS_UPDATE_USER` | `bool` | `True` | Update the local user on every successful CAS login. |
| `CAS_USERMODEL_FIELD` | `str` | `"username"` | Field on your Django user model used to look up the user. |
| `CAS_MATCH_FIELD_ATTR` | `str` | `"cas:user"` | CAS attribute matched against `CAS_USERMODEL_FIELD`. `"cas:user"` uses the returned username. |
| `CAS_MAP_USERDATA` | `dict[str, str]` | `{}` | Mapping of `{user_model_field: cas_attribute_name}` applied by `map_user_data()`. |

## Redirects & Errors

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_REDIRECT_FIELD` | `str` | `"next"` | Query parameter holding the post-login redirect target. |
| `CAS_REDIRECT_HTTPS_ONLY` | `bool` | `False` | Restrict post-login redirect URLs to HTTPS. |
| `CAS_LOGIN_REDIRECT_URL` | `str` | `"/"` | Fallback URL or URL name after login when no `next` URL is provided. |
| `CAS_LOGOUT_REDIRECT_URL` | `str` | `"/"` | URL passed as `service` when redirecting to CAS logout. |
| `CAS_ERROR_REDIRECT_URL` | `str` | `"/"` | URL or URL name to redirect to when authentication fails. |
| `CAS_ERROR_MSG` | `str` | `"Your account does not exist or is not authorized to log in."` | Message stored in Django `messages` (or returned on proxy 403) when auth fails. |

## Proxy (Service-to-Service)

| Setting | Type | Default | Description |
| --- | --- | --- | --- |
| `CAS_PROXY_CALLBACK_URL` | `str \| None` | `None` | HTTPS callback URL where CAS sends PGTs. Leave `None` to disable PGT requests. |
| `CAS_PROXY_CREATE_TABLE` | `bool` | `False` | Set to `True` so Django migrations create and manage the PGT storage table. |
| `CAS_PROXY_TABLE_NAME` | `str` | `"auth_cas_user_proxy"` | Database table name used by `CASUserProxy`. |
| `CAS_PROXY_SESSION_FIELD` | `str` | `"_cas_user_proxy"` | Session key storing the primary key of the user's `CASUserProxy` record. |
| `CAS_PROXY_TICKET_HEADER` | `str` | `"X-CAS-Ticket"` | HTTP header read by `CASProxyMiddleware` and DRF `CASProxyTicketAuthentication`. |
| `CAS_ALLOWED_PROXIES` | `list[str]` | `[]` | Allowed proxy callback URLs when validating incoming `PT-` proxy tickets. |
