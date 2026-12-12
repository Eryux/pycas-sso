# FAQs

This page contains a set of questions and answers about common issues when using PyCAS-SSO with Django.

## How to filter CAS users in Django ?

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

## How to map groups or permissions ?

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
