# Service-to-service

CAS proxy tickets allow **Service A** to call **Service B** on behalf of an authenticated user:

- **Caller role (Service A)**: Receives a **Proxy Granting Ticket (PGT)** during login, exchanges it for a one-time **Proxy Ticket (PT)**, and sends that PT to Service B.
- **Receiver role (Service B)**: Reads the `PT-` ticket from an HTTP header (default `X-CAS-Ticket`), validates it with CAS, and injects a `CASAuthenticatedUser`.

---

## 1. Call Another Service (Requesting a PGT and PT)

```{note}
Complete the standard setup in [Quick start](./howto.md) before enabling proxy tickets.
```

### Enable `cas_proxy_callback_url`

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

### Store `pgt_iou` on Login and `pgtId` on Callback

When CAS validates a service ticket, it returns a `pgt_iou` in `CASAuthenticatedUser.pgt_iou` and separately calls your `cas_proxy_callback_url` with `?pgtIou=...&pgtId=...`. Save both in a `UserProxy` table keyed by `pgt_iou`:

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
    # ... existing user lookup/create logic from Quick start ...
    request.session["user_id"] = db_user.id

    if user.pgt_iou is not None:
        request.session["user_pgt"] = user.pgt_iou

        db_proxy = (
            await db.execute(
                select(UserProxy).where(UserProxy.pgt_iou == user.pgt_iou)
            )
        ).scalar_one_or_none()

        if not db_proxy:
            db_proxy = UserProxy(user_id=db_user.id, pgt_iou=user.pgt_iou)
            db.add(db_proxy)
        else:
            db_proxy.user_id = db_user.id

        await db.commit()

    return RedirectResponse(url=next or "/")


@app.get("/auth/callback")
async def proxy_callback(db: Database, pgtIou: str, pgtId: str):
    db_proxy = (
        await db.execute(select(UserProxy).where(UserProxy.pgt_iou == pgtIou))
    ).scalar_one_or_none()

    if db_proxy is None:
        db_proxy = UserProxy(pgt_iou=pgtIou, pgt_id=pgtId)
        db.add(db_proxy)
    else:
        db_proxy.pgt_id = pgtId

    await db.commit()
    return {"status": "ok"}
```

### Exchange the PGT for a PT and Call Service B

```python
import httpx
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select
from pycas_sso.apps.fastapi.utils import get_proxy_ticket


@app.get("/api/proxy/call")
async def call_remote_service(request: Request, db: Database, user: RequireUser):
    pgt_iou = request.session.get("user_pgt")
    if pgt_iou is None:
        raise HTTPException(400, "No PGT associated with the current session.")

    db_proxy = (
        await db.execute(
            select(UserProxy).where(
                UserProxy.pgt_iou == pgt_iou,
                UserProxy.user_id == user.id,
            )
        )
    ).scalar_one_or_none()

    if db_proxy is None or db_proxy.pgt_id is None:
        raise HTTPException(400, "No PGT found for the current user.")

    target_service = "https://api.example.com/v1/auth"
    proxy_ticket = await get_proxy_ticket(request, db_proxy.pgt_id, target_service)

    async with httpx.AsyncClient() as http_client:
        response = await http_client.get(
            target_service,
            headers={"X-CAS-Ticket": proxy_ticket},
        )

    return JSONResponse(response.json())
```

---

## 2. Protect Routes with a Proxy Ticket

On the receiving API, configure `cas_allowed_proxies` and use the `CASProxyAuthentication` dependency. It reads the ticket from `cas_proxy_ticket_header` (default `X-CAS-Ticket`):

```python
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import select
from pycas_sso.apps.fastapi import CASSettings, setup_pycas
from pycas_sso.apps.fastapi.deps import CASAuthenticatedUser, CASProxyAuthentication

app = FastAPI()

settings = CASSettings(
    cas_endpoint="https://cas.example.com/protocol/cas",
    cas_service_url="https://api.example.com/v1/auth",
    cas_login_url="https://api.example.com/v1/auth",
    cas_allowed_proxies=["https://app.example.com/auth/callback"],
)

setup_pycas(app, settings=settings)


@app.get("/v1/auth")
async def proxy_protected(
    db: Database,
    user: Annotated[CASAuthenticatedUser, Depends(CASProxyAuthentication())],
):
    db_user = (
        await db.execute(select(User).where(User.username == user.username))
    ).scalar_one_or_none()

    if db_user is None:
        raise HTTPException(401, "Proxy ticket is valid, but user is not authorized.")

    return JSONResponse({
        "user_id": db_user.id,
        "username": db_user.username,
    })
```
