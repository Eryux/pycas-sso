# SPDX-License-Identifier: BSD-3-Clause

from .backend import CASAuthenticationBackend
from .config import get_setting


def get_backend() -> CASAuthenticationBackend:
    """
        Retrieve CASAuthenticationBackend.
    """
    from flask import current_app, g

    if "pycas_sso_backend" not in g:
        g.pycass_sso_backend = current_app.extensions["pycas_sso"]
    return g.pycass_sso_backend


def proxy_ticket_required(view):
    """
        Authenticate user by a CAS Proxy Ticket provided in request headers
        and set g.proxy_user with CASServiceValidateData instance.
    """
    from functools import wraps
    from werkzeug.exceptions import Forbidden
    from flask import g, request

    @wraps(view)
    def wrapper(*args, **kwargs):
        ticket = request.headers.get(
            get_setting("CAS_PROXY_TICKET_HEADER"), None
        )

        if not ticket:
            raise Forbidden(get_setting("CAS_ERROR_MSG"))

        user = get_backend().authenticate(ticket = ticket)

        if user:
            # Verify user data by calling method in CAS_VALIDATE_FUNC.
            # This allow application to filter users.
            is_valid_user = True
            for func in get_setting("CAS_VALIDATE_FUNC"):
                if not func(user):
                    is_valid_user = False
                    break

            if is_valid_user:
                g.proxy_user = user
                return view(*args, **kwargs)

        raise Forbidden(get_setting("CAS_ERROR_MSG"))
    
    return wrapper