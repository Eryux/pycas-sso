# SPDX-License-Identifier: BSD-3-Clause

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


CAS_DEFAULT_SETTINGS = {
    "CAS_CLIENT_HTTPLIB": "default",
    "CAS_CLIENT_KWARGS": {},
    "CAS_VERSION": 2,
    "CAS_CREATE_USER": False,
    "CAS_UPDATE_USER": True,
    "CAS_USERMODEL_FIELD": "username",
    "CAS_MATCH_FIELD_ATTR": "cas:user",
    "CAS_MAP_USERDATA": {},
    "CAS_ALLOWED_PROXIES": [],
    "CAS_REDIRECT_FIELD": "next",
    "CAS_ERROR_MSG": "Your account does not exist or is not authorized to log in.",
    "CAS_REDIRECT_HTTPS_ONLY": False,
    "CAS_LOGIN_REDIRECT_URL": "/",
    "CAS_LOGOUT_REDIRECT_URL": "/",
    "CAS_ERROR_REDIRECT_URL": "/",
    "CAS_PROXY_CALLBACK_URL": None,
    "CAS_PROXY_SESSION_FIELD": "_cas_user_proxy",
    "CAS_PROXY_TICKET_HEADER": "X-CAS-Ticket",
    "CAS_PROXY_TABLE_NAME": "auth_cas_user_proxy",
    "CAS_PROXY_CREATE_TABLE": False
}


def get_from_settings(attr: str):
    """Retrieve a CAS setting value from Django settings.

    Falls back to ``CAS_DEFAULT_SETTINGS`` when the attribute is optional and
    not explicitly defined in Django settings.

    Args:
        attr (str): Name of the setting to retrieve.

    Returns:
        Any: The configured setting value, or its default value if defined in
            ``CAS_DEFAULT_SETTINGS``.

    Raises:
        ImproperlyConfigured: If the setting is missing from Django settings
            and has no default value.
    """
    try:
        if attr in CAS_DEFAULT_SETTINGS:
            return getattr(settings, attr, CAS_DEFAULT_SETTINGS[attr])
        return getattr(settings, attr)
    except AttributeError:
        raise ImproperlyConfigured(f"Setting {attr} is missing.")