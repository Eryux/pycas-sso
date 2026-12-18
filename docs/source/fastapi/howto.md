# Quick start

```{note}
FastAPI integration with PyCAS-SSO is only available in concurrency mode (async.) with `httpx` or `httpx2`.
```

## Prerequisites

- FastAPI with standard dependencies: `fastapi[standard]`
- PyCAS-SSO 1.0 or newer
- pydantic-settings

## 1. Setup

The preparation mainly consists of attaching a CAS configuration to your FastAPI application. To do this, use the `setup_pycas` method included in `pycas_sso.apps.fastapi`. To modify the configurations, define an instance of `CASSettings` with your parameters and pass it as a parameter to `setup_pycas`.

```python
from fastapi import FastAPI
from pycas_sso.apps.fastapi import setup_pycas
from pycas_sso.apps.fastapi.config import CASSettings

app = FastAPI()

settings = CASSettings(
    cas_endpoint = "https://cas.local/protocol/cas",
    cas_service_url = "https://myapp.local/auth/redirect",
    cas_login_url = "https://myapp.local/auth/redirect"
)

setup_pycas(app, settings = settings)
```

The list of parameters is available on the page: [Configuration](./config.md).

## 2. Login users

To connect CAS users to your application, you will need to:
- Redirect unauthenticated users to the CAS login form;
- Validate the `Service Token (ST)` returned by CAS and retrieve the CAS user information once connected.

To redirect your users to the CAS login form, you can use the `get_login_url` function from `pycas_sso.apps.fastapi.urls`:

```python
from fastapi import Request
from pycas_sso.apps.fastapi.urls import get_login_url

...

@app.get("/auth/login")
async def login(request: Request, next: str|None = None):
    return RedirectResponse(
        url = await get_login_url(request)
    )
```

```{note}
The `next` attribute is used to redirect the user to a target page once the user is authenticated on the application. The `get_login_url` method retrieves the attribute directly from `request`, depending on the `cas_redirect_field` parameter.

If you have modified the `cas_redirect_field` parameter, then adapt your view accordingly.
```

To validate the `Service Token (ST)` and retrieve the CAS user information, we use the `CASServiceAuthentication` dependency provided in `pycas_sso.apps.fastapi.deps`:

```python
from typing import Annotated
from pycas_sso.apps.fastapi.deps import CASAuthenticatedUser, CASServiceAuthentication

@app.get("/auth/redirect")
async def login_redirect(
    request: Request,
    user: Annotated[CASAuthenticatedUser, Depends(CASServiceAuthentication())],
    next: str | None = None
):
    """
    The page the user is redirected to after logging in via the CAS form.
    Validates the ticket received in the parameter and connects the user 
    to the application.
    """
    pass
```

```{note}
`user` contains an instance of `CASAuthenticatedUser`, `user.username` returns the CAS username and `user.attrs` is a dictionary containing the CAS user attributes.
```

Here is a more concrete example by associating the CAS user with an application user stored in the database. This example uses the [SQLAlchemy](https://www.sqlalchemy.org/) library and [sessions](https://starlette.dev/middleware/).

```python
@app.get("/auth/redirect")
async def login_redirect(
    request: Request,
    db: Database, 
    user: Annotated[CASAuthenticatedUser, Depends(CASServiceAuthentication())],
    next: str | None = None
):
    # The user's information is retrieved from the database.
    q = await db.execute(
        select(User).where(User.username == user.username)
    )
    db_user = q.scalar_one_or_none()
    
    if not db_user:
        # If the user does not exist, it creates a new user account
        db_user = User()
        db_user.username = user.username
        db_user.email = user.attrs["mail"]
        db.add(db_user)
        await db.commit()
    else:
        # If the user account exists, the email address is updated
        db_user.email = user.attrs["mail"]
        await db.commit()
    
    # The user is logged into the application, 
    # and their user ID is stored in the session
    request.session["user_id"] = db_user.id
    
    # The user is redirected to next or homepage.
    if next is not None and len(next) > 0:
        return RedirectResponse(url = next)
    return RedirectResponse(url = '/')
```

## 3. Manage logout

To log out a user, create a view that will be responsible for logging the user out of your application and then redirecting the user to the CAS logout page. You can retrieve the CAS logout URL with the `get_logout_url` function from `pycas_sso.apps.fastapi.urls`:

```python
@app.get("/auth/logout")
async def logout(request: Request, user: RequireUser):
    """
    Disconnects the user from the application and then 
    redirects them to CAS to complete the CAS logout
    """
    # Disconnecting the user from the application
    request.session.pop("user_id", None)
    
    # CAS logout for the user
    return RedirectResponse(url = await get_logout_url(request))
```

You can set the redirection URL after logout by modifying the `cas_logout_redirect_url` parameter.

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PyCAS-SSO API Reference](../api/index)
