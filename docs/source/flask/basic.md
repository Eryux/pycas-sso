# Quick start

```{note}
Flask integration with PyCAS-SSO is only available in synchronous mode.
```

## Prerequisites

- Flask 3+
- PyCAS-SSO 1.0 or newer
- requests or httpx/2 library


## 1. Implement authentication logic for your application

By default, Flask does not include an authentication or user system. PyCAS-SSO provides the necessary tools to integrate the CAS authentication workflow in Flask, but it is up to you to develop the bridge between the CAS user and your application.

To illustrate how to implement your authentication logic, we will use the example of an application that stores its users in a `User` table in a database. We will use the [SQLAlchemy](https://flask-sqlalchemy.readthedocs.io/en/stable/) library for model definition and database.

Here is the model we will use for the `User` table:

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


### 1.1. Login

We will start by implementing the login logic:

- Create an `auth.py` file at the root of your Flask application.

- Add a `login(CASServiceValidateData)` function to this file:

```python
# auth.py
from flask import request, session, g

from pycas_sso.schemas import CASServiceValidateData

from .extensions import db
from .models import User

def login(user: CASServiceValidateData):
    """
        This function handles authentication in your application
        from a CAS-authenticated user received as a parameter.

        This function will be called from the `auth:cas.login` view,
        so you can use request, session, g, etc.
    """
    # Retrieve the user corresponding to the CAS user
    q = db.session.execute(
        db.select(User).where(User.username == user.username)
    )
    db_user = q.scalar_one_or_none()

    if not db_user:
        # The user does not exist in the database, so we create it
        db_user = User()
        db_user.username = user.username
        db_user.email = user.attrs["mail"]
        db.session.add(db_user)
        db.session.commit()
    else:
        # The user exists, we update their email
        db_user.email = user.attrs["mail"]
        db.session.commit()

    # Authenticate the user in the application by storing
    # their ID in the session
    session["user_id"] = db_user.id
```

- Then, modify the `CAS_LOGIN_CALLBACK = login` parameter:

```python
from auth import login

class CasConfig:

    CAS_LOGIN_CALLBACK = login
```

### 1.2. Filter CAS users

It may be legitimate to filter the CAS users who can connect to your application. To do this, it is preferable to create one or more filtering functions separated from the login logic:

```python
# auth.py
...

def validate_email(user: CASServiceValidateData) -> bool:
    """
        Verify that the CAS user's email address ends
        with "@example.com".

        This function will be called from the `auth:cas.login` view,
        so you can use request, session, g, etc.

        If the CAS user validation fails, your `login` method
        will not be called and the user will be redirected to the error page.
    """
    return "mail" in user.attrs and user.attrs["mail"].endswith("@example.com")
```

- Add your filters to the `CAS_VALIDATE_FUNC` parameter list:

```python
from auth import login, validate_email

class CasConfig:
    ...
    CAS_VALIDATE_FUNC = [validate_email, ...]
```

### 1.3. Logout

In the same way as for [1.1. Login](./basic.md#11-login):

- Add a `logout()` function:

```python
# auth.py
...

def logout():
    """
        This function handles user logout in your
        application.

        This function will be called from the `auth:cas.logout` view
        before the CAS logout request, so you can use requests, session, g, etc.
    """
    # Remove `user_id` from the user's session
    session.pop()
```

- Finally, modify the `CAS_LOGOUT_CALLBACK = logout` parameter:

```python
from auth import login, logout

class CasConfig:
    ...
    CAS_LOGOUT_CALLBACK = logout
```


## 2. Configuration

For the PyCAS-SSO integration to work correctly, you must define some parameters. In this example, we will use Flask's [configuring from Python files](https://flask.palletsprojects.com/en/stable/config/#configuring-from-python-files) method with a `CasConfig` class to define the application's CAS parameters.

```python
# settings.py

from auth import login, logout, validate_email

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
    CAS_VALIDATE_FUNC = [validate_email]

    # Method implementing your application login logic
    CAS_LOGIN_CALLBACK = login

    # Method implementing your application logout logic
    CAS_LOGOUT_CALLBACK = logout

    # View to redirect user after login if `next` is not specified
    CAS_LOGIN_REDIRECT_URL = "homepage"

    # URL to redirect after user logout
    CAS_LOGOUT_REDIRECT_URL = "https://myapp.local/"

    # View to redirect user if login fails
    CAS_ERROR_REDIRECT_URL = "login_error"
```

The list of all configuration options is available on the page: [Configuration](./configs.md).


## 3. Load the extension in your application

- Add the extension: `pycas_sso.apps.flask.extension.CASAuthentication`  to your Flask application:

```python
from flask import Flask

from pycas_sso.apps.flask.extension import CASAuthentication

app = Flask(__name__)
...

# Load CAS configuration for the application
app.config.from_object('myapp.settings.CasConfig')

# Load the extension
cas = CASAuthentication()
cas.init_app(app)
```

The extension adds the views: `auth:cas.login`, `auth:cas.logout`, and `auth:cas.proxy_callback`. By default, the URL prefix is: `/auth/cas`, you can modify it during application initialization when loading the extension:

```python
cas.init_app(app, route_prefix = '/auth/cas')
```

## 4. Login and Logout

- To have users connect, redirect them to the login page:

```html
<p>You are not connected, please <a href="{{ url_for('auth:cas.login') }}">Log in</a> first.</p>
```

- To log out a user, redirect them to the logout page:

```html
<p>Hello, <b>{{ g.user.username }}</b>. [<a href="{{ url_for('auth:cas.logout') }}">Log out</a>]</p>
```


## 5. Error display

If an error occurs during authentication (the user validation fails), the error will be stored using Flask's `flash()` function.

```python
@app.route("/auth/error")
def login_error():
    return render_template('error.html')
```

```html
<h1>Log in failed</h1>
<ul style="text-align: center; list-style: none;">
    {% for message in get_flashed_messages() %}
        <li style="color: red;">{{ message }}</li>
    {% endfor %}
</ul>
<p><a href="{{ url_for('homepage') }}">Return to homepage</a></p>
```

You can modify the error message by changing the `CAS_ERROR_MSG` option.


## Resources

- [Flask Documentation](https://flask.palletsprojects.com/en/stable/)
- [PyCAS-SSO API Reference](../api/index)
