# Quick start

This guide sets up CAS login and logout in a Django project.

## Prerequisites

- Django **5.2+** or **6+**
- PyCAS-SSO **1.0+**
- `httpx`, `httpx2`, or `requests`

```{danger}
Do **not** use `aiohttp` with Django. Django may run synchronous code even under ASGI, and `aiohttp` only supports async requests.
```

---

## 1. Configure `settings.py`

Add `pycas_sso.apps.django` to `INSTALLED_APPS` and enable `CASAuthenticationBackend`:

```python
INSTALLED_APPS = [
    # ...
    "pycas_sso.apps.django",
    "your_app",
]

AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "pycas_sso.apps.django.backend.CASAuthenticationBackend",
]
```

```{note}
You can remove `ModelBackend` to disable password-based login, but doing so also disables standard username/password login for the Django admin site.
```

Then add the minimal CAS settings:

```python
# Required
CAS_ENDPOINT = "https://cas.example.com/protocol/cas"
CAS_SERVICE_URL = "https://app.example.com/login"
CAS_LOGIN_URL = "https://app.example.com/login"

# Redirects
CAS_LOGIN_REDIRECT_URL = "/"
CAS_LOGOUT_REDIRECT_URL = "https://app.example.com/"
CAS_ERROR_REDIRECT_URL = "/login/error"

# User creation & attribute mapping
CAS_CREATE_USER = True
CAS_UPDATE_USER = True
CAS_MATCH_FIELD_ATTR = "cas:user"
CAS_MAP_USERDATA = {
    "email": "mail",
    "first_name": "givenName",
    "last_name": "sn",
}
```

See [Configuration](./configs.md) for every available setting and its default value.

---

## 2. Add URL Routes

Register the login, logout, and error views in `urls.py`:

```python
from django.urls import path
from pycas_sso.apps.django.views import CASLoginView, CASLogoutView
from . import views

urlpatterns = [
    # ...
    path("login/error", views.error_page, name="login-error"),
    path("login", CASLoginView.as_view(), name="login"),
    path("logout", CASLogoutView.as_view(), name="logout"),
]
```

If you run Django with **ASGI**, use the async views instead:

```python
from django.urls import path
from pycas_sso.apps.django.views import CASLoginViewAsync, CASLogoutViewAsync
from . import views

urlpatterns = [
    # ...
    path("login/error", views.error_page, name="login-error"),
    path("login", CASLoginViewAsync.as_view(), name="login"),
    path("logout", CASLogoutViewAsync.as_view(), name="logout"),
]
```

```{note}
PyCAS-SSO does not ship a default error view. Create your own view at `CAS_ERROR_REDIRECT_URL`.
```

---

## 3. Link Login and Logout

Use Django's URL names in your templates:

```html
{% if user.is_authenticated %}
  <p>Hello, <strong>{{ user.username }}</strong>. <a href="{% url 'logout' %}">Log out</a></p>
{% else %}
  <p>Please <a href="{% url 'login' %}">log in</a>.</p>
{% endif %}
```

To make `@login_required` redirect unauthenticated users to CAS login automatically, set `LOGIN_URL` in `settings.py`:

```python
LOGIN_URL = "login"
```

---

## 4. Display Authentication Errors

When authentication fails (for example, the user does not exist when `CAS_CREATE_USER = False`, is inactive, or is rejected by custom validation), PyCAS-SSO adds the message from `CAS_ERROR_MSG` to Django's `messages` framework and redirects to `CAS_ERROR_REDIRECT_URL`.

```html
{% if messages %}
  <ul>
    {% for message in messages %}
      <li>{{ message }}</li>
    {% endfor %}
  </ul>
{% endif %}
```

---

## 5. Customize Authentication

### Filter Which CAS Users Can Log In

By default, any valid CAS user is accepted. To restrict access (for example, by email domain or group membership), subclass `CASAuthenticationBackend` and override **both** `validate()` and `avalidate()`:

```python
# myapp/auth.py
from pycas_sso.apps.django.backend import CASAuthenticationBackend
from pycas_sso.schemas import CASServiceValidateData


class CustomCASAuthenticationBackend(CASAuthenticationBackend):
    def validate(self, data: CASServiceValidateData) -> bool:
        """Allow only staff users with an @example.com email."""
        attrs = data.attrs or {}
        email = attrs.get("mail", "")
        groups = attrs.get("memberOf", [])
        return email.endswith("@example.com") and "staff" in groups

    async def avalidate(self, data: CASServiceValidateData) -> bool:
        """Implement both sync and async methods."""
        return self.validate(data)
```

Then register your subclass in `AUTHENTICATION_BACKENDS`:

```python
AUTHENTICATION_BACKENDS = [
    "django.contrib.auth.backends.ModelBackend",
    "myapp.auth.CustomCASAuthenticationBackend",
]
```

### Advanced Attribute & Group Mapping

For custom logic beyond `CAS_MAP_USERDATA` (such as syncing Django groups or flags), override `update_user()` and `aupdate_user()`:

```python
# myapp/auth.py
from django.contrib.auth.models import Group, User
from pycas_sso.apps.django.backend import CASAuthenticationBackend
from pycas_sso.schemas import CASServiceValidateData


class CustomCASAuthenticationBackend(CASAuthenticationBackend):
    def update_user(self, user: User, data: CASServiceValidateData) -> User:
        user = self.map_user_data(user, data)
        groups = (data.attrs or {}).get("memberOf", [])

        user.is_staff = "staff" in groups
        admin_group = Group.objects.get(name="administrator")
        if "administrator" in groups:
            user.groups.add(admin_group)
        else:
            user.groups.remove(admin_group)

        user.save()
        return user

    async def aupdate_user(self, user: User, data: CASServiceValidateData) -> User:
        user = self.map_user_data(user, data)
        groups = (data.attrs or {}).get("memberOf", [])

        user.is_staff = "staff" in groups
        admin_group = await Group.objects.aget(name="administrator")
        if "administrator" in groups:
            await user.groups.aadd(admin_group)
        else:
            await user.groups.aremove(admin_group)

        await user.asave()
        return user
```

```{note}
`update_user()` / `aupdate_user()` run when a user is created (`CAS_CREATE_USER = True`) and on every subsequent login when `CAS_UPDATE_USER = True`.
```

---

## Resources

- [Django Authentication Documentation](https://docs.djangoproject.com/en/6.1/topics/auth/)
- [Django API Reference](./api.md)
- [PyCAS-SSO API Reference](../api/index)
