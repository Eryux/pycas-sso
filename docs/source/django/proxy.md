# Service-to-service

CAS proxy tickets allow **Service A** to call **Service B** on behalf of an authenticated user:

- **Caller role (Service A)**: Receives a **Proxy Granting Ticket (PGT)** during login, exchanges it for a one-time **Proxy Ticket (PT)**, and sends that PT to Service B.
- **Receiver role (Service B)**: Reads the `PT-` ticket from an HTTP header (default `X-CAS-Ticket`), validates it with CAS, and authenticates the user.

---

## 1. Call Another Service (Requesting a PGT and PT)

```{note}
Complete the standard setup in [Quick start](./basic.md) before enabling proxy tickets.
```

### Enable PGT Storage

In `settings.py`:

```python
CAS_PROXY_CALLBACK_URL = "https://app.example.com/login/proxy/callback"
CAS_PROXY_CREATE_TABLE = True
```

Then run migrations to create the `CASUserProxy` table (default name: `auth_cas_user_proxy`, customizable via `CAS_PROXY_TABLE_NAME`):

```bash
python manage.py makemigrations pycas_sso
python manage.py migrate
```

### Register the Proxy Callback View

In `urls.py`:

```python
from django.urls import path
from pycas_sso.apps.django.views import CASProxyCallbackView

urlpatterns = [
    # ...
    path(
        "login/proxy/callback",
        CASProxyCallbackView.as_view(),
        name="cas-proxy-callback",
    ),
]
```

For ASGI, use `CASProxyCallbackViewAsync`:

```python
from django.urls import path
from pycas_sso.apps.django.views import CASProxyCallbackViewAsync

urlpatterns = [
    # ...
    path(
        "login/proxy/callback",
        CASProxyCallbackViewAsync.as_view(),
        name="cas-proxy-callback",
    ),
]
```

When a user logs in, CAS sends `pgtIou` and `pgtId` to `CASProxyCallbackView`, which stores them in `CASUserProxy`. `CASLoginView` links the same `pgtIou` to the authenticated user and saves the record ID in the session.

### Generate a Proxy Ticket and Call the Remote Service

**Synchronous view:**

```python
import requests
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from pycas_sso.apps.django.model import CASUserProxy


@login_required
def call_remote_service(request):
    target_service = "https://api.example.com/protected"
    proxy_ticket = CASUserProxy.objects.get_proxy_ticket(request, target_service)

    response = requests.get(
        target_service,
        headers={"X-CAS-Ticket": proxy_ticket},
    )
    return HttpResponse(response.content)
```

**Asynchronous view (ASGI + `httpx`):**

```python
import httpx
from django.http import HttpResponse
from pycas_sso.apps.django.model import CASUserProxy


async def call_remote_service(request):
    target_service = "https://api.example.com/protected"
    proxy_ticket = await CASUserProxy.objects.aget_proxy_ticket(request, target_service)

    async with httpx.AsyncClient() as http_client:
        response = await http_client.get(
            target_service,
            headers={"X-CAS-Ticket": proxy_ticket},
        )
    return HttpResponse(response.content)
```

---

## 2. Authenticate Incoming Requests with a Proxy Ticket

To accept requests carrying a proxy ticket header (default `X-CAS-Ticket`), enable `CASProxyMiddleware` in `settings.py`:

```python
INSTALLED_APPS = [
    # ...
    "pycas_sso.apps.django",
    "your_app",
]

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "pycas_sso.apps.django.backend.CASAuthenticationBackend",
]

MIDDLEWARE = [
    # ...
    "pycas_sso.apps.django.middleware.CASProxyMiddleware",
]

CAS_ENDPOINT = "https://cas.example.com/protocol/cas"
CAS_SERVICE_URL = "https://api.example.com/protected"
CAS_LOGIN_URL = "https://api.example.com/protected"
CAS_CREATE_USER = True
CAS_UPDATE_USER = True
CAS_MATCH_FIELD_ATTR = "cas:user"
CAS_MAP_USERDATA = {
    "email": "mail",
    "first_name": "givenName",
    "last_name": "sn",
}

# Only allow proxy tickets issued via these proxy callback URLs
CAS_ALLOWED_PROXIES = ["https://app.example.com/login/proxy/callback"]
```

`CASProxyMiddleware` validates the ticket found in `CAS_PROXY_TICKET_HEADER`, verifies the proxy URL is listed in `CAS_ALLOWED_PROXIES`, and sets `request.user` (or returns HTTP `403 Forbidden` on failure). It supports both sync and async Django middleware stacks.

Protected views can then use standard Django authentication:

```python
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse


@login_required
def protected(request):
    return JsonResponse({
        "user_id": request.user.pk,
        "username": request.user.username,
    })
```
