# Quick start

## Prerequisites

- `fastapi[standard]`
- PyCAS-SSO **1.0+**
- `pydantic-settings`
- `httpx2` or `httpx`

```{note}
The FastAPI integration is async-only and uses `httpx` or `httpx2` (default: `httpx2`).
```

---

## 1. Attach CAS Settings to Your App

Call `setup_pycas()` with a `CASSettings` instance:

```python
from fastapi import FastAPI
from pycas_sso.apps.fastapi import CASSettings, setup_pycas

app = FastAPI()

settings = CASSettings(
    cas_endpoint="https://cas.example.com/protocol/cas",
    cas_service_url="https://app.example.com/auth/redirect",
    cas_login_url="https://app.example.com/auth/redirect",
)

setup_pycas(app, settings=settings)
```

Because `CASSettings` inherits from `pydantic_settings.BaseSettings`, values can also be loaded from environment variables or a `.env` file. See [Configuration](./config.md) for all options.

---

## 2. Redirect Users to CAS Login

Use `get_login_url()` to build the CAS login URL. It automatically forwards the `next` query parameter (controlled by `cas_redirect_field`) when present:

```python
from fastapi import Request
from fastapi.responses import RedirectResponse
from pycas_sso.apps.fastapi.urls import get_login_url


@app.get("/auth/login")
async def login(request: Request, next: str | None = None):
    return RedirectResponse(url=await get_login_url(request))
```

---

## 3. Validate the Ticket on Callback

Use the `CASServiceAuthentication` dependency on your callback route. It reads `?ticket=ST-...`, validates it against CAS, and injects a `CASAuthenticatedUser` model (`username`, `pgt_iou`, `attrs`, `proxies`):

```python
from typing import Annotated
from fastapi import Depends, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from pycas_sso.apps.fastapi.deps import CASAuthenticatedUser, CASServiceAuthentication


@app.get("/auth/redirect")
async def login_redirect(
    request: Request,
    db: Database,
    user: Annotated[CASAuthenticatedUser, Depends(CASServiceAuthentication())],
    next: str | None = None,
):
    email = user.attrs.get("mail") if user.attrs else None

    db_user = (
        await db.execute(select(User).where(User.username == user.username))
    ).scalar_one_or_none()

    if not db_user:
        db_user = User(username=user.username, email=email)
        db.add(db_user)
    else:
        db_user.email = email

    await db.commit()
    request.session["user_id"] = db_user.id

    return RedirectResponse(url=next or "/")
```

```{note}
If `cas_version=1`, CAS does not return user attributes, so `user.attrs` may be empty or `None`.
```

---

## 4. Handle Logout

Clear your application session, then redirect to the URL returned by `get_logout_url()`:

```python
from fastapi import Request
from fastapi.responses import RedirectResponse
from pycas_sso.apps.fastapi.urls import get_logout_url


@app.get("/auth/logout")
async def logout(request: Request):
    request.session.pop("user_id", None)
    return RedirectResponse(url=await get_logout_url(request))
```

Configure where CAS redirects after logout with `cas_logout_redirect_url`.

---

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [FastAPI API Reference](./api.md)
- [PyCAS-SSO API Reference](../api/index)
