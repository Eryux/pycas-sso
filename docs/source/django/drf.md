# REST Framework (DRF)

Choose the authentication setup that matches how your API receives credentials:

| Scenario | Recommended Setup |
| --- | --- |
| Browser users already logged in via `CASLoginView` | DRF `SessionAuthentication` |
| Proxy tickets validated globally by `CASProxyMiddleware` | DRF `SessionAuthentication` |
| Proxy tickets validated **only** on specific DRF views | `CASProxyTicketAuthentication` |

## Using `CASProxyTicketAuthentication`

If you are **not** using `CASProxyMiddleware`, add `pycas_sso.apps.rest_framework.authentication.CASProxyTicketAuthentication` to your view (or DRF `DEFAULT_AUTHENTICATION_CLASSES`):

```python
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from pycas_sso.apps.rest_framework.authentication import CASProxyTicketAuthentication


class ExampleView(APIView):
    authentication_classes = [CASProxyTicketAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"user": str(request.user)})
```

It reads the ticket from the `CAS_PROXY_TICKET_HEADER` header (default `X-CAS-Ticket`), checks that it starts with `PT-`, and delegates validation to Django's `CASAuthenticationBackend`.

```{warning}
Do **not** enable both `CASProxyMiddleware` and `CASProxyTicketAuthentication` on the same request. CAS proxy tickets are single-use: once validated by the middleware, the ticket cannot be validated again by DRF and authentication will fail.
```
