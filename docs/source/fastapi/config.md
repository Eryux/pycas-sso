# Configuration

The configuration of the PyCAS-SSO FastAPI module relies on the `pydantic-settings` module: [Pydantic: Settings management](https://pydantic.dev/docs/validation/latest/concepts/pydantic_settings/).

The `CASSettings` class in `pycas_sso.apps.fastapi.config` contains all options for the module. You can customize these options as follows:

```python
from fastapi import FastAPI
from pycas_sso.apps.fastapi import setup_pycas
from pycas_sso.apps.fastapi.config import CASSettings

app = FastAPI()

settings = CASSettings(
    cas_endpoint = "https://cas.local/protocol/cas",
    cas_service_url = "https://myapp.local/auth/redirect",
    cas_login_url = "https://myapp.local/auth/redirect",
    cas_proxy_callback_url = "https://myapp.local/auth/callback"
)

setup_pycas(app, settings = settings)
```

Parameters can then be retrieved in views thanks to the `get_settings` function:

```python
from fastapi import FastAPI, Request
from pycas_sso.apps.fastapi.config import get_settings

app = FastAPI()

...

@app.get("/")
async def homepage(request: Request):
    pycas_settings = get_settings(request)
```

Or as a dependency:

```python
from typing import Annotated
from fastapi import FastAPI, Depends
from pycas_sso.apps.fastapi.config import CASSettings, get_settings

app = FastAPI()

...

@app.get("/")
async def homepage(pycas_settings: Annotated[CASSetting, Depends(get_settings)]):
    pass
```

## List of options

```python
class CASSettings(BaseSettings):

    # CAS provider URL
    # ---
    # required: yes
    cas_endpoint: str = ""

    # FQDN of the login view from your application.
    # This field is passed as a service argument when redirecting user to
    # the CAS login page. It must be authorized by CAS provider.
    # ---
    # required: yes
    cas_service_url: str = ""

    # FQDN of the page where user will be redirected after logged to CAS.
    # This is the page that will receive the CAS service ticket.
    # ---
    # required: yes
    cas_login_url: str = ""

    # HTTP client library used by PyCAS-SSO. If `default` is specified, it will select
    # the first compatible library installed otherwise choose between httpx or httpx2.
    cas_client_http_lib: str = "httpx2"

    # HTTP client additional parameters passed during initialization.
    # This is useful to set the request timeout or other option. Available options are
    # specific to the HTTP client.
    cas_client_kwargs: dict[str, Any] = {}

    # CAS protocol version
    # Can be: 1,2 or 3. This integration does not support SAML/CAS.
    cas_version: int = 2

    # Query parameter where the page to redirect the user after log in is stored
    cas_redirect_field: str = "next"

    # Default page URL to redirect user after log out.
    cas_logout_redirect_url: str = ""

    # List of allowed services to use proxy ticket for user authentication.
    cas_allowed_proxies: list[str] = []

    # FQDN of the page CAS provider will send the proxy granting ticket to the
    # application after user log in. If the value is set to None, PGT will not be
    # asked to CAS provider.
    cas_proxy_callback_url: str | None = None

    # Header attribute name that contain proxy ticket used by `CASProxyAuthentication`
    # to authenticate user.
    cas_proxy_ticket_header: str = "X-CAS-Ticket"
```
