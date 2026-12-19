# Service-to-service

CAS proxy tickets allow **Service A** to call **Service B** on behalf of an authenticated user:

- **Caller role (Service A)**: Receives a **Proxy Granting Ticket (PGT)** during login, exchanges it for a one-time **Proxy Ticket (PT)**, and sends that PT to Service B.
- **Receiver role (Service B)**: Reads the `PT-` ticket from an HTTP header (default `X-CAS-Ticket`), validates it with CAS, and exposes the user as `g.proxy_user`.

---

## 1. Call Another Service (Requesting a PGT and PT)

```{note}
Complete the standard setup in [Quick start](./basic.md) before enabling proxy tickets.
```

### Add a `UserProxy` Model

Using the same SQLAlchemy setup as [Quick start](./basic.md#1-implement-your-auth-callbacks), add a table to store `pgt_iou` / `pgt_id` pairs:

```python
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Index, String, func as db_func
from sqlalchemy.orm import Mapped, mapped_column
from .extensions import db


class UserProxy(db.Model):
    __tablename__ = "auth_user_proxy"
    __table_args__ = (Index("idx_auth_user_proxy_pgt_iou", "pgt_iou"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("auth_user.id", ondelete="CASCADE")
    )
    pgt_iou: Mapped[str] = mapped_column(String(254))
    pgt_id: Mapped[str | None] = mapped_column(String(254))
    date_added: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        server_default=db_func.now(),
    )
```

### Store the PGTIOU and PGTID

In `auth.py`, update `login()` to link `user.proxy_granting_ticket` (the `pgtIou`) to the logged-in user, and add a `save_proxy_granting_ticket` callback:

```python
# auth.py
from flask import session
from .extensions import db
from .models import UserProxy


def login(user):
    # ... existing user lookup/create logic from Quick start ...
    session["user_id"] = db_user.id

    if user.proxy_granting_ticket is not None:
        session["user_pgt"] = user.proxy_granting_ticket

        db_proxy = db.session.execute(
            db.select(UserProxy).where(
                UserProxy.pgt_iou == user.proxy_granting_ticket
            )
        ).scalar_one_or_none()

        if not db_proxy:
            db_proxy = UserProxy(
                user_id=db_user.id,
                pgt_iou=user.proxy_granting_ticket,
            )
            db.session.add(db_proxy)
        else:
            db_proxy.user_id = db_user.id

        db.session.commit()


def save_proxy_granting_ticket(pgt_iou: str, pgt_id: str):
    """Called by the `auth:cas.proxy_callback` view."""
    db_proxy = db.session.execute(
        db.select(UserProxy).where(UserProxy.pgt_iou == pgt_iou)
    ).scalar_one_or_none()

    if not db_proxy:
        db_proxy = UserProxy(pgt_iou=pgt_iou, pgt_id=pgt_id)
        db.session.add(db_proxy)
    else:
        db_proxy.pgt_id = pgt_id

    db.session.commit()
```

Enable both settings in your `CasConfig`:

```python
from .auth import login, save_proxy_granting_ticket


class CasConfig:
    # ...
    CAS_LOGIN_CALLBACK = login
    CAS_PROXY_CALLBACK = save_proxy_granting_ticket
    CAS_PROXY_CALLBACK_URL = "https://app.example.com/auth/cas/proxy/callback"
```

### Request a Proxy Ticket and Call the Remote Service

```python
import requests
from flask import session
from werkzeug.exceptions import BadRequest, Forbidden
from pycas_sso.apps.flask.utils import get_backend


@app.route("/proxy/call")
def proxy_ticket_call():
    if "user_id" not in session or "user_pgt" not in session:
        raise Forbidden()

    db_proxy = db.session.execute(
        db.select(UserProxy).where(
            UserProxy.pgt_iou == session["user_pgt"],
            UserProxy.user_id == session["user_id"],
        )
    ).scalar_one_or_none()

    if db_proxy is None or db_proxy.pgt_id is None:
        raise BadRequest("No PGT found for the current user.")

    target_service = "https://api.example.com/proxy/protected"
    proxy_ticket = get_backend().get_proxy_ticket(db_proxy.pgt_id, target_service)

    response = requests.get(
        target_service,
        headers={"X-CAS-Ticket": proxy_ticket},
    )
    return response.content
```

---

## 2. Protect Routes with a Proxy Ticket

To authenticate incoming requests carrying a `PT-` ticket header (default `X-CAS-Ticket`), configure `CAS_ALLOWED_PROXIES`:

```python
class CasConfig:
    CAS_ENDPOINT = "https://cas.example.com/protocol/cas"
    CAS_SERVICE_URL = "https://api.example.com/auth/cas/login"
    CAS_LOGIN_URL = "https://api.example.com/auth/cas/login"
    CAS_CLIENT_HTTPLIB = "requests"
    CAS_VALIDATE_FUNC = []
    CAS_ALLOWED_PROXIES = ["https://app.example.com/auth/cas/proxy/callback"]
```

Then decorate protected views with `@proxy_ticket_required`. The validated `CASServiceValidateData` is attached to `g.proxy_user`:

```python
from flask import g
from pycas_sso.apps.flask.utils import proxy_ticket_required


@app.route("/proxy/protected")
@proxy_ticket_required
def proxy_protected():
    return g.proxy_user.username
```

If the header is missing, invalid, rejected by `CAS_ALLOWED_PROXIES`, or rejected by `CAS_VALIDATE_FUNC`, the decorator raises `403 Forbidden`.
