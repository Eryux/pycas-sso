# Service-to-service

The proxy system allows authenticating users from service A on service B using a Proxy Ticket (PT) sent to application B and obtained by application A via a Proxy Granting Ticket (PGT).

PyCAS-SSO provides the necessary tools to retrieve the proxy granting ticket sent by the CAS provider after service validation, and to retrieve a proxy ticket from the CAS provider by providing the proxy granting ticket. PyCAS-SSO also implements a way to authenticate CAS users using a proxy ticket received in the request header.


## Retrieve PGT and send request to another service

```{note}
You must have already configured your application for CAS authentication before continuing. If not, follow the [Quick start](./basic.md) page.
```

### 1. Implement the application logic

As with user authentication, before starting, we need to define the logic that will bridge the data returned by CAS and your application. We will need to store the Proxy Granting Tickets returned by CAS and be able to associate them with a user.

To illustrate how to implement these logics, we will use the same examples as in [Quick start](./basic.md#implement-authentication-logic). A `User` table and the use of [SQLAlchemy](https://flask-sqlalchemy.readthedocs.io/en/stable/).

```python
from sqlalchemy import String
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column

from .extensions import db

class User(db.Model):

    __tablename__ = "auth_user"

    id: Mapped[int] = mapped_column(primary_key = True, autoincrement = True)

    username: Mapped[str] = mapped_column(String(48))

    email: Mapped[str | None] = mapped_column(String(124))
```

We will add a `UserProxy` model which will be responsible for storing our PGTs and the associations with users:

```python
from datetime import datetime

from sqlalchemy import String, DateTime, ForeignKey, Index
from sqlalchemy import func as db_func

...

class UserProxy(db.Model):

    id: Mapped[int] = mapped_column(primary_key = True, autoincrement = True)

    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("auth_user.id", ondelete = "CASCADE")
    )

    pgt_iou: Mapped[str] = mapped_column(String(254))

    pgt_id: Mapped[str | None] = mapped_column(String(254))

    date_added: Mapped[datetime] = mapped_column(
        DateTime(timezone = False),
        server_default = db_func.now()
    )

    __tablename__ = "auth_user_proxy"

    __table_args__ = (
        Index("idx_auth_user_proxy_pgt_iou", "pgt_iou"),
    )
```

In the `auth.py` file, if you have followed [Quick start](./basic.md#login), you should have a `login(...)` function. At the end of this function, we will save the PGTIOU transmitted by the CAS provider in the database.

```python
# auth.py

def login(user):
    ...

    # Authenticate the user in the application by storing
    # their ID in the session
    session["user_id"] = db_user.id

    # Save or associate PGTIOU if it returned by the CAS provider
    if user.proxy_granting_ticket is not None:
        # Store it in session, a user may have multiple session and
        # so multiple PGT associated
        session["user_pgt"] = user.proxy_granting_ticket

        # Retrieve the entry corresponding to the PGTIOU
        q = db.session.execute(
            db.select(UserProxy).where(
                UserProxy.pgt_iou == user.proxy_granting_ticket
            )
        )

        db_proxy = q.scalar_one_or_none()
        if not db_proxy:
            # If no entry matches, we create it and associate
            # the user with the PGTIOU
            db_proxy = UserProxy()
            db_proxy.user_id = db_user.id
            db_proxy.pgt_iou = user.proxy_granting_ticket
            db.session.add(db_proxy)
            db.session.commit()
        else:
            # Update the entry by associating the user with the PGTIOU
            db_proxy.user_id = db_user.id
            db.session.commit()
```

Next, still in the same file, we will create a method to save the Proxy Granting Ticket transmitted by the CAS provider in the database.

```python
def save_proxy_granting_ticket(pgt_iou:str, pgt_id:str):
    """
        Store PGTIOU and PGTID for a later use.

        This function will be called from the `auth:cas.proxy_callback` view,
        so you can use request, session, g etc.
    """
    # Retrieve the entry corresponding to the PGTIOU
    q = db.session.execute(
        db.select(UserProxy).where(
            UserProxy.pgt_iou == pgt_iou
        )
    )

    db_proxy = q.scalar_one_or_none()
    if not db_proxy:
        # If no entry matches, we create it
        db_proxy = UserProxy()
        db_proxy.pgt_iou = pgt_iou
        db_proxy.pgt_id = pgt_id
        db.session.add(db_proxy)
        db.session.commit()
    else:
        # Otherwise, update the entry with the PGTID
        db_proxy.pgt_id = pgt_id
        db.session.commit()
```

Finally, we change the `CAS_PROXY_CALLBACK = save_proxy_granting_ticket` parameter and also configure the `CAS_PROXY_CALLBACK_URL` parameter:

```python
from auth import login, save_proxy_granting_ticket

class CasConfig:
    ...
    CAS_PROXY_CALLBACK = save_proxy_granting_ticket

    CAS_PROXY_CALLBACK_URL = "https://myapp.local/auth/cas/proxy/callback"
```


### 2. Retrieve a Proxy Ticket using a PGT

In a view of your application:

```python
import requests

from flask import session
from werkzeug.exceptions import Forbidden, HTTPException

from pycas_sso.apps.flask.utils import get_backend

...

@app.route('/proxy/call')
def proxy_ticket_call():
    # Check if the user is connected and has a PGTIOU 
    # attached to their session.
    if "user_id" not in session or "user_pgt" not in session:
        raise Forbidden()
    pgt_iou = session["user_pgt"]

    # Retrieve the PGT corresponding to the user and the PGTIOU
    q = db.session.execute(
        db.select(UserProxy).where(
            UserProxy.pgt_iou == pgt_iou,
            UserProxy.user_id == user.id
        )
    )
    db_proxy = q.scalar_one_or_none()

    if db_proxy is None or db_proxy.pgt_id is None:
        raise HTTpException("PGT for user not found.")
    
    # Retrieve a Proxy Ticket using the PGT
    proxy_ticket = get_backend().get_proxy_ticket(
        db_proxy.pgt_id,
        "https://myotherapp.local/protected"
    )

    # Use the PT to send a request to the remote service
    r = requests.get(service, params = {'ticket': proxy_ticket})

    return r.content
```


## Authenticate with CAS Proxy Ticket

Unlike basic authentication using Service Tickets, using Proxy Tickets for authentication requires less configuration and setup.

```python
# settings.py

class CasConfig:

    # CAS provider URL
    CAS_ENDPOINT = "https://cas.local/protocol/cas"

    # FQDN of the login view from your application
    CAS_SERVICE_URL = "https://myapp.local/auth/cas/login"

    # FQDN of the page where user will be redirected after logging into CAS.
    CAS_LOGIN_URL = "https://myapp.local/auth/cas/login"

    # HTTP client library used by PyCAS-SSO (requests or httpx)
    CAS_CLIENT_HTTPLIB = "requests"

    # Filtering methods used to filter CAS user after authentication
    # and before login
    CAS_VALIDATE_FUNC = []

    # List of allowed services to use proxy ticket for user authentication
    CAS_ALLOWED_PROXIES = []
```

The list of all configuration options is available on the page: [Configuration](./configs.md).

Next, use the `pycas_sso.apps.flask.utils.proxy_ticket_required` decorator on your views to require a valid proxy ticket from the request. CAS user information is available in the view via `g.proxy_user`:

```python
from pycas_sso.apps.flask.utils import proxy_ticket_required

...

@app.route("/proxy/protected")
@proxy_ticket_required
def proxy_protected():
    """
        This view is only accessible if the request contains a
        valid Proxy Ticket for the service.

        g.proxy_user contains CAS user information in the
        CASServiceValidateData format
    """
    return g.proxy_user.username
```

```{note}
The `proxy_ticket_required` decorator will retrieve the proxy ticket transmitted in the request's headers (X-CAS-Ticket by default) and then validate the proxy ticket.
```
