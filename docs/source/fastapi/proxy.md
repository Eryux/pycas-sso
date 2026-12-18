# Service-to-service

The proxy system allows authenticating users from service A on service B using a Proxy Ticket (PT) sent to application B and obtained by application A via a Proxy Granting Ticket (PGT).

PyCAS-SSO provides the necessary tools to retrieve the proxy granting ticket sent by the CAS provider after service validation, and to retrieve a proxy ticket from the CAS provider by providing the proxy granting ticket. PyCAS-SSO also provides a dependency to authenticate CAS users using a proxy ticket received in the request header.

## Retrieve PGT and send request to another service

```{note}
You must have already configured your application for CAS authentication before continuing. If not, follow the [Quick start](./basic.md) page.
```

When the user's `Service Ticket (ST)` is validated and the CAS user information is returned to the application, a `PGT-IOU` token is also transmitted. This token allows identifying the ownership of a `Proxy Granting Ticket (PGT)` for the user. This token is stored in `CASAuthenticatedUser.pgt_iou`.

You must modify your view responsible for user authentication in the application to store and associate this token with a user in your application:

```python
@app.get("/auth/redirect")
async def login_redirect(
    request: Request,
    db: Database, 
    user: Annotated[CASAuthenticatedUser, Depends(CASServiceAuthentication())],
    next: str | None = None
):
    """
    The page the user is redirected to after logging in via the CAS form.
    Validates the ticket received in the parameter and connects the user 
    to the application. If the user does not exist in the application, 
    it adds them. 
    
    Also retrieves and stores the pgtIou transmitted by the CAS provider 
    and associates it with the user.
    """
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
    
    # Saves the PGT and associates it with the user
    if user.pgt_iou is not None:
        request.session["user_pgt"] = user.pgt_iou
    
        q = await db.execute(
            select(UserProxy).where(
                UserProxy.pgt_iou == user.pgt_iou
            )
        )
    
        db_proxy = q.scalar_one_or_none()
        if not db_proxy:
            db_proxy = UserProxy()
            db_proxy.user_id = db_user.id
            db_proxy.pgt_iou = user.pgt_iou
            db.add(db_proxy)
            await db.commit()
        else:
            db_proxy.user_id = db_user.id
            await db.commit()
    
    # The user is redirected to next or homepage.
    if next is not None and len(next) > 0:
        return RedirectResponse(url = next)
    return RedirectResponse(url = '/')
```

At the same time, the CAS provider will directly transmit the `Proxy Granting Ticket (PGT)` to your application as a parameter in the URL defined by the `cas_proxy_callback_url` option:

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

```python
@app.get("/auth/callback")
async def login_callback(db: Database, pgtIou: str, pgtId: str):
    """
    Retrieves the PGT sent by the CAS provider and stores it in the database.
    """
    q = await db.execute(
        select(UserProxy).where(UserProxy.pgt_iou == pgtIou)
    )
    
    db_proxy = q.scalar_one_or_none()
    if db_proxy is None:
        db_proxy = UserProxy()
        db_proxy.pgt_iou = pgtIou
        db_proxy.pgt_id = pgtId
        db.add(db_proxy)
        await db.commit()
    else:
        db_proxy.pgt_id = pgtId
        await db.commit()
```

Now that we have the `Proxy Granting Ticket (PGT)` and can associate it with a user logged into the application, we can retrieve a `Proxy Ticket (PT)` and contact another service:

```python
@app.get("/api/proxy/ticket")
async def proxy_ticket(request: Request, db: Database, user: RequireUser):
    """
    Retrieves a Proxy Ticket from the CAS provider using the associated
    PGT for the user.
    """
    pgt_iou = request.session.get("user_pgt")
    
    if pgt_iou is None:
        raise HTTPException(400, "Connected user doesn't have PGT associated.")
    
    q = await db.execute(
        select(UserProxy).where(
            UserProxy.pgt_iou == pgt_iou,
            UserProxy.user_id == user.id
        )
    )
    
    db_proxy = q.scalar_one_or_none()
    if db_proxy is not None:
        settings = get_settings(request)
    
        pt = await get_proxy_ticket(
            request,
            db_proxy.pgt_id,
            settings.cas_service_url
        )
    
        async with httpx.AsyncClient() as http_client:
            r = await http_client.get(service, params = {'ticket': proxy_ticket})
    
        return JSONResponse(r.json())
    
    raise HTTPException(400, "Connected user doesn't have PGT associated.")
```

## Authenticate with a CAS Proxy Ticket

To validate a proxy ticket and retrieve the CAS user information in your application, use the `CASProxyAuthentication` dependency. This dependency retrieves the PT from the header defined by `cas_proxy_ticket_header` (X-CAS-Ticket by default). Also ensure that you define the allowed proxies in `cas_allowed_proxies`.

```python
from fastapi import FastAPI
from pycas_sso.apps.fastapi import setup_pycas
from pycas_sso.apps.fastapi.config import CASSettings

app = FastAPI()

settings = CASSettings(
    cas_endpoint = "https://cas.local/protocol/cas",
    cas_service_url = "https://myapi.local/v1/auth",
    cas_login_url = "https://myapi.local/v1/auth",
    cas_allowed_proxies = ['https://myapp.local/auth/callback']
)

setup_pycas(app, settings = settings)
```

```python
from pycas_sso.apps.fastapi.deps import CASProxyAuthentication

@app.get("/v1/auth")
async def proxy_protected(
    db: Database,
    user: Annotated[CASAuthenticatedUser, Depends(CASProxyAuthentication())]
):
    """
    Validates the Proxy Ticket received via headers and returns the
    corresponding user.
    """
    q = await db.execute(
        select(User).where(
            User.username == user.username
        )
    )
    
    db_user = q.scalar_one_or_none()
    if db_user is not None:
        return JSONResponse({ 
            "user_id": db_user.id,
            "username": db_user.username
        })
    
    raise HTTPException(401, "Proxy Ticket is valid but user is not.")
```
