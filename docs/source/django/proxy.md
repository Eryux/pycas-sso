# Sevice-to-service

The proxy system allows authenticating users from service A on service B using a Proxy Ticket (PT) sent to application B and obtained by application A via a Proxy Granting Ticket (PGT).

PyCAS-SSO provides the necessary tools to retrieve and store the proxy granting ticket sent by the CAS provider after service validation, and to retrieve a proxy ticket from the CAS provider by providing the proxy granting ticket. PyCAS-SSO also implements a way to authenticate users using a proxy ticket received in the request header.


## Retrieve PGT and send request to another service

```{note}
You must have already configured your application for CAS authentication before continuing. If not, see the [Authenticate user with PyCAS-SSO in Django](./basic.md) page.
```

- In your Django `settings.py` file:

```python
# FQDN of the page CAS provider will send the proxy granting ticket to the
# application after user log in. If the value is set to None, PGT will not be
# asked to CAS provider.
CAS_PROXY_CALLBACK_URL = "https://myapp.local/login/proxy/callback"

# Set either or not table for storing user PGT must be created and managed by
# Django's migration.
CAS_PROXY_CREATE_TABLE = True
```

This will enable the retrieval of the proxy granting ticket during user authentication with CAS.

- Configure your database in order to store user PGTs:

```bash
python ./manage.py makemigrations pycas_sso \
    && python ./manage.py migrate
```

```{note}
You can change the table name by modifying the `CAS_PROXY_TABLE_NAME` parameter. The default name is `auth_cas_user_proxy`.
```

- Declare the view in the `urls.py` file:

```python
from pycas_sso.apps.django.views import CASProxyCallbackView

urlpatterns = [
    ...
    path('login/proxy/callback', CASProxyCallbackView.as_view(), name='login/proxy/callback'),
]
```

Or if you use `ASGI`:

```python
from pycas_sso.apps.django.views import CASProxyCallbackViewAsync

urlpatterns = [
    ...
    path('login/proxy/callback', CASProxyCallbackViewAsync.as_view(), name='login/proxy/callback'),
]
```

When the CAS authentication backend verifies the authentication with the provider, if the authentication is valid, the provider will send the PGT to the URL specified by `CAS_PROXY_CALLBACK_URL`. The `CASProxyCallbackView` view retrieves the transmitted PGT and stores it in the database.

On the user side, the `CASLoginView` view associates the PGT with the authenticated user thanks to the `pgt_iou` parameter transmitted by the CAS provider.

- Finally, to send request to a remote service using CAS, in a view:

```python
import requests

from django.http import HttpResponse
from django.contrib.auth.decorators import login_required

from pycas_sso.apps.django.model import CASUserProxy

@login_required
def myview(request):
    service = "https://myotherapp.local/auth"

    # We generate a proxy ticket for the connected user and the
    # remote service to contact:
    proxy_ticket = CASUserProxy.objects.get_proxy_ticket(request, service)

    # We can now use the PT to send a request the remote service:
    r = requests.get(service, params = {'ticket': proxy_ticket})

    return HttpResponse(r.content)
```

Or if you use `ASGI` and `httpx`:

```python
import httpx

...

async def myview(request):
    service = "https://myotherapp.local/auth"

    # We generate a proxy ticket for the connected user and the
    # remote service to contact:
    proxy_ticket = await CASUserProxy.objects.aget_proxy_ticket(request, service)

    # We can now use the PT to send a request the remote service:
    async with httpx.AsyncClient() as http_client:
        r = await http_client.get(service, params = {'ticket': proxy_ticket})

    return HttpResponse(r.content)
```


## Authenticate with CAS Proxy Ticket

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

- Add `pycas_sso.apps.django.middleware.CASProxyMiddleware` to the `MIDDLEWARE` list:

```python
MIDDLEWARE = [
    ...
    'pycas_sso.apps.django.middleware.CASProxyMiddleware',
]
```

```{note}
The `CASProxyMiddleware` middleware will retrieve the proxy ticket transmitted in the request's headers (X-CAS-Ticket by default) and then validate the proxy ticket and assign the user in `request.user`.
```

- Then add and configure these options at the end of the file:

```python
# CAS provider URL
CAS_ENDPOINT = "https://cas.local/protocol/cas"

# Specify the CAS attribute used to match the username on the application.
# By default is set to `cas:user` which is the username provided by CAS.
CAS_MATCH_FIELD_ATTR = "cas:user"

# Map user CAS attributes to User instance.
# Value must be a dict[str,str] where key is the attribute from User model and
# value is the CAS attribute name.
# For more advanced mapping, check the FAQ >> How to map groups or permissions ?
CAS_MAP_USERDATA = { "email": "mail", "last_name": "sn", "first_name": "givenName" }

# Create and add user to the application
CAS_CREATE_USER = True

# Update User attribute on the application after the User logged in with CAS.
# Note: CAS_CREATE_USER = True will always trigger a user update.
CAS_UPDATE_USER = True

# List of allowed services to use proxy ticket for user authentication.
CAS_ALLOWED_PROXIES = ['https://myapp.local/login/proxy/callback']
```

To restrict access to a view, you can use the `login_required` decorator:

```python
import json

from django.http import HttpResponse
from django.contrib.auth.decorators import login_required

@login_required
def protected(request):
    data = { 
        "user_id": request.user.pk,
        "username": request.user.username
    }

    return HttpResponse(json.dumps(data), content_type = "application/json")
```
