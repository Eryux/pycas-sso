# Quick start

## Prerequisites

- Django 5.2+ or 6+
- PyCAS-SSO 1.0 or newer
- requests or httpx/2 library

```{danger}
While PyCAS-SSO is compatible with `aiohttp`, it's **not recommended** for Django integration due to its lack of support for synchronous request, even though Django uses `ASGI` it might call synchronous codes.
```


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

More configuration options are available, consult [PyCAS-SSO configuration for Django](./configs.md) for the full list.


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

### Filter CAS user before login

By default, the PyCAS-SSO Django backend allows all users with valid CAS authentication to authenticate to the application.

It may be desirable to limit application access to a specific type of user, for example, those with a specific email domain or belonging to a particular user group.

To achieve this with PyCAS-SSO, you need to create a custom Django authentication backend that inherits from `pycas_sso.apps.django.backend.CASAuthenticationBackend` and override the `validate` and `avalidate` methods.

```python
# file: myapp/auth.py

from pycas_sso.schemas import CASServiceValidateData
from pycas_sso.apps.django.backend import CASAuthenticationBackend

class CustomCASAuthenticationBackend(CASAuthenticationBackend):

    def validate(self, data: CASServiceValidateData) -> bool:
        """
        Check if CAS user has an email that ends with @example.com and
        if they are a member of the staff group.
        """
        return "mail" in data.attrs \
            and data.attrs["mail"].endswith("@example.com") \
            and "memberOf" in data.attrs \
            and "staff" in data.attrs["memberOf"]

    
    async def avalidate(self, data: CASServiceValidateData) -> bool:
        """
        Even if you don't plan to use ASGI mode or async, complete both methods,
        async and sync.
        """
        return self.validate(data)
```

Then, instead of putting `pycas_sso.apps.django.backend.CASAuthenticationBackend` in `AUTHENTICATION_BACKENDS` in settings, put your own custom authentication back-end

```python
AUTHENTICATION_BACKENDS = [
    ...
    'myapp.auth.CustomCASAuthenticationBackend'
]
```

---

### Advanced attribute mapping

The Django integration of PyCAS-SSO supports simple mapping of CAS attributes to user attributes using the `CAS_MAP_USERDATA` parameter.

If you want to perform more complex attribute mapping, such as dynamically assigning groups to users, you will need to create your own custom authentication backend that inherits from `pycas_sso.apps.django.backend.CASAuthenticationBackend` and override the `update_user` and `aupdate_user` methods.

```python
# file: myapp/auth.py

from django.contrib.auth.models import User, Group
from pycas_sso.schemas import CASServiceValidateData
from pycas_sso.apps.django.backend import CASAuthenticationBackend

class CustomCASAuthenticationBackend(CASAuthenticationBackend):

    def update_user(self, user: User, data: CASServiceValidateData):
        """
            Update user data (map user attributes then save).
        """
        # Perform the classic attribute mapping with `CAS_MAP_USERDATA`
        user = self.map_user_data(user, data)

        if "memberOf" in data.attrs:
            # Set user as staff if they are a member of the staff group
            user.is_staff = "staff" in data.attrs["memberOf"]

            if "administrator" in data.attrs["memberOf"]:
                # Add administrator group if user is in the admin group
                user.groups.add(
                    Group.object.get(name = 'administrator')
                )
            else:
                # Remove administrator group if user is not in the admin group
                user.groups.remove(
                    Group.object.get(name = 'administrator')
                )
        
        # Don't forget to save changes
        user.save()

        # Finally, return the user model instance
        return user

    def aupdate_user(self, user: User, data: CASServiceValidateData):
        """
            Same as `update_user` but in an async context.
            Even if you don't plan to use ASGI mode or async, complete both methods,
            async and sync.
        """
        user = self.map_user_data(user, data)

        if "memberOf" in data.attrs:
            user.is_staff = "staff" in data.attrs["memberOf"]

            if "administrator" in data.attrs["memberOf"]:
                await user.groups.aadd(
                    await Group.object.aget(name = 'administrator')
                )
            else:
                await user.groups.aremove(
                    await Group.object.aget(name = 'administrator')
                )

        await user.asave()
        return user
```

```{note}
The `update_user` and `aupdate_user` methods are called when creating a new user if `CAS_CREATE_USER = True` and after valid authentication of a user if `CAS_UPDATE_USER = True`.
```

Then, instead of putting `pycas_sso.apps.django.backend.CASAuthenticationBackend` in `AUTHENTICATION_BACKENDS` in settings, put your own custom authentication back-end

```python
AUTHENTICATION_BACKENDS = [
    ...
    'myapp.auth.CustomCASAuthenticationBackend'
]
```


## Resources

- [User authentication in Django](https://docs.djangoproject.com/en/6.1/topics/auth/)
- [PyCAS-SSO API Reference](../api/index)