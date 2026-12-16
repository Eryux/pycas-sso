# REST Framework (DRF)

Django REST framework is a Django extension dedicated to building REST APIs. Authentication in DRF views is different from Django views. To authenticate a CAS user in DRF, you can use the PyCAS-SSO Django integration and then use the [SessionAuthentication](https://www.django-rest-framework.org/api-guide/authentication/) module.

For **Proxy Ticket** authentication, which is quite common in the case of a remote API working with CAS, if you are already using the middleware: `pycas_sso.apps.django.middleware.CASProxyMiddleware`, then use the `SessionAuthentication` module from DRF again.

The `SessionAuthentication` module works by checking if a user is present and valid in `request.user`. `CASProxyMiddleware` retrieves the Proxy Ticket, validates it, then retrieves the Django user associated with the CAS user and injects it into `request.user`.

If you are not using `CASProxyMiddleware`, you can use the following module in your DRF views: `pycas_sso.apps.rest_framework.authentication.CASProxyTicketAuthentication`. This module is specifically designed for DRF; it inherits from the `BaseAuthentication` class of the `rest_framework.authentication` module.

```python
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from pycas_sso.apps.rest_framework.authentication import CASProxyTicketAuthentication

class ExampleView(APIView):
    authentication_classes = [CASProxyTicketAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        content = {
            'user': str(request.user)
        }
        return Response(content)
```

```{warning}
Do not use `CASProxyTicketAuthentication` if you are already using `CASProxyMiddleware`. A Proxy Ticket is only valid once; if it has already been validated by `CASProxyMiddleware`, it cannot be validated again by `CASProxyTicketAuthentication` and authentication will fail.
```
