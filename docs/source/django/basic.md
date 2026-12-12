# Quick start

## Prerequisites

- Django 5.2+ or 6+
- PyCAS-SSO 1.0.0 or newer
- requests or httpx library

While PyCAS-SSO is compatible with `aiohttp`, it's **not recommended** for Django integration due to its lack of support for synchronous request, even though Django uses `ASGI`.


## 1. Set-up

In your Django `settings.py` file:

- Add `pycas_sso.apps.django` to `INSTALLED_APPS` before your application and add `pycas_sso.apps.django.backend.CASAuthenticationBackend` to the `AUTHENTICATION_BACKENDS` list:

```python
INSTALLED_APPS = [
    ...
    'pycas_sso.apps.django',
    'your_app'
]
```

```python
AUTHENTICATION_BACKENDS = [
    'django.contrib.auth.backends.ModelBackend',
    'pycas_sso.apps.django.backend.CASAuthenticationBackend'
]
```

```{note}
If you do not want to allow authentication using Django's default system, you can remove the `django.contrib.auth.backends.ModelBackend` line but removing will make authentication via the Django admin panel not possible.
```

- Then adds and configure these options at the end of the file:

```python
# CAS provider URL
CAS_ENDPOINT = "https://cas.local/protocol/cas"

# FQDN of the login view from your application
CAS_SERVICE_URL = "https://myapp.local/login"

# FQDN of the page where user will be redirected after logged to CAS.
CAS_LOGIN_URL = "https://myapp.local/login"

# URL to redirect after user logout
CAS_LOGOUT_REDIRECT_URL = "https://myapp.local/"

# URI to redirect user if authentication fail
CAS_ERROR_REDIRECT_URL = "/login/error"

# Specify the CAS attribute used to match the username on the application.
# By default is set to `cas:user` which is the username provided by CAS.
CAS_MATCH_FIELD_ATTR = "cas:user"

# Map user CAS attributes to User instance.
# Value must be a dict[str,str] where key is the attribute from User model and
# value is the CAS attribute name.
# For more advanced mapping, check the FAQ >> How to map groups or permissions ?
CAS_MAP_USERDATA = { "email": "mail", "last_name": "sn", "first_name": "givenName" }

# Create and add user to the application
CAS_CREATE_USER = True

# Update User attribute on the application after the User logged in with CAS.
# Note: CAS_CREATE_USER = True will always trigger an user update.
CAS_UPDATE_USER = True
```

More configuration options are available, consult [PyCAS-SSO configuration for Django](./configuration.md) for the full list.


## 2. Declare views

Edit the `urls.py` file and add the following views:

```python
from pycas_sso.apps.django.views import CASLoginView, CASLogoutView

urlpatterns = [
    ...

    # pycas_sso does not have view for the error page, see part 4.
    path('login/error', views.error_page, name='login/error'),

    path('login', CASLoginView.as_view(), name='login'),
    path('logout', CASLogoutView.as_view(), name='logout'),
]
```

Or if you use `ASGI`:

```python
from pycas_sso.apps.django.views import CASLoginViewAsync, CASLogoutViewAsync

urlpatterns = [
    ...

    path('login', CASLoginViewAsync.as_view(), name='login'),
    path('logout', CASLogoutViewAsync.as_view(), name='logout'),
]
```


## 3. Login and Logout

- To have users log in, redirect them to the login page:

```html
<p>You are not connected, please <a href="{% url 'login' %}">log in</a> first.</p>
```

You can also edit the `LOGIN_URL` configuration option in the `settings.py` file:

```python
LOGIN_URL = CAS_LOGIN_SERVICE
```

Then views protected by the `@login_required` decorator will then redirect to the CAS login page if the user is not logged in.

- To log out users, redirect them to the logout page:

```html
<p>Hello, <b>{{ user.username }}</b>. [<a href="{% url 'logout' %}">Log out</a>]</p>
```


## 4. Error display

If an error occurs during user authentication (the user does not exist in the application or does not have authorization to log in), the error is stored in the sessions using Django's `messages` module.

```html
<ul style="text-align: center;">
    {% for message in messages %}
        <li style="color: red;">{{ message }}</li>
    {% endfor %}
</ul>
```

You can modify the error message by changing the `CAS_ERROR_MSG` parameter.


## 5. Go Further

For usage of CAS as service-to-service using CAS proxy module, go on [Using CAS Proxy with PyCAS-SSO and Django](./proxy.md).

Also check the [list of configuration options](./configuration.md) and the [FAQ](./faq.md) to discover more possibilities and advanced usages.


## Resources

- [User authentication in Django](https://docs.djangoproject.com/en/6.1/topics/auth/)
- [PyCAS-SSO API Reference](../api/index)