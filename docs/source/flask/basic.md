# Quick start

## Prerequisites

- Flask **3+**
- PyCAS-SSO **1.0+**
- `httpx`, `httpx2`, or `requests`

```{note}
The Flask integration is synchronous only.
```

---

## 1. Implement Your Auth Callbacks

Flask does not include a built-in user model or session login system, so you provide small callback functions that connect CAS responses to your application.

The examples below assume a SQLAlchemy `User` model:

```python
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from .extensions import db


class User(db.Model):
    __tablename__ = "auth_user"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(48))
    email: Mapped[str | None] = mapped_column(String(124))
```

Create an `auth.py` module with your login, optional validator, and logout callbacks:

```python
# auth.py
from flask import session
from pycas_sso.schemas import CASServiceValidateData
from .extensions import db
from .models import User


def validate_email(user: CASServiceValidateData) -> bool:
    """Optional filter: allow only @example.com email addresses.

    Called from the `auth:cas.login` view before `login()`.
    If any validator returns False, login is aborted and the user is
    redirected to `CAS_ERROR_REDIRECT_URL`.
    """
    attrs = user.attrs or {}
    return attrs.get("mail", "").endswith("@example.com")


def login(user: CASServiceValidateData):
    """Create or update the local user and store their ID in session."""
    email = (user.attrs or {}).get("mail")

    db_user = db.session.execute(
        db.select(User).where(User.username == user.username)
    ).scalar_one_or_none()

    if not db_user:
        db_user = User(username=user.username, email=email)
        db.session.add(db_user)
    else:
        db_user.email = email

    db.session.commit()
    session["user_id"] = db_user.id


def logout():
    """Remove the user from your application session before CAS logout."""
    session.pop("user_id", None)
```

All callbacks run inside the Flask request context, so `request`, `session`, and `g` are available.

---

## 2. Configure the Extension

Define a configuration object (for example in `settings.py`):

```python
# settings.py
from .auth import login, logout, validate_email


class CasConfig:
    # Required
    CAS_ENDPOINT = "https://cas.example.com/protocol/cas"
    CAS_SERVICE_URL = "https://app.example.com/auth/cas/login"
    CAS_LOGIN_URL = "https://app.example.com/auth/cas/login"

    # HTTP client (optional; "default" auto-detects)
    CAS_CLIENT_HTTPLIB = "requests"

    # Callbacks
    CAS_VALIDATE_FUNC = [validate_email]
    CAS_LOGIN_CALLBACK = login
    CAS_LOGOUT_CALLBACK = logout

    # Flask endpoint names passed to url_for()
    CAS_LOGIN_REDIRECT_URL = "homepage"
    CAS_ERROR_REDIRECT_URL = "login_error"

    # Full URL passed to CAS logout ?service=...
    CAS_LOGOUT_REDIRECT_URL = "https://app.example.com/"
```

```{note}
In Flask, `CAS_LOGIN_REDIRECT_URL` and `CAS_ERROR_REDIRECT_URL` are passed to `url_for(...)`, so set them to **Flask endpoint names** (like `"homepage"`), not raw URL paths.
```

See [Configuration](./configs.md) for all available options and defaults.

---

## 3. Register the Extension

```python
from flask import Flask
from pycas_sso.apps.flask.extension import CASAuthentication

app = Flask(__name__)
app.config.from_object("myapp.settings.CasConfig")

cas = CASAuthentication()
cas.init_app(app)
```

This registers the blueprint `auth:cas` under `/auth/cas` with three routes:
- `auth:cas.login` (`/auth/cas/login`)
- `auth:cas.logout` (`/auth/cas/logout`)
- `auth:cas.proxy_callback` (`/auth/cas/proxy/callback`)

You can change the URL prefix when initializing:

```python
cas.init_app(app, route_prefix="/sso")
```

---

## 4. Link Login and Logout

```html
<a href="{{ url_for('auth:cas.login') }}">Log in</a>
<a href="{{ url_for('auth:cas.logout') }}">Log out</a>
```

---

## 5. Display Authentication Errors

If ticket validation succeeds but a validator in `CAS_VALIDATE_FUNC` rejects the user, PyCAS-SSO flashes `CAS_ERROR_MSG` under the `"error"` category and redirects to `CAS_ERROR_REDIRECT_URL`.

```python
from flask import render_template

@app.route("/auth/error")
def login_error():
    return render_template("error.html")
```

```html
<h1>Log in failed</h1>
<ul>
  {% for message in get_flashed_messages() %}
    <li>{{ message }}</li>
  {% endfor %}
</ul>
<p><a href="{{ url_for('homepage') }}">Return to homepage</a></p>
```

---

## Resources

- [Flask Documentation](https://flask.palletsprojects.com/en/stable/)
- [Flask API Reference](./api.md)
- [PyCAS-SSO API Reference](../api/index)
