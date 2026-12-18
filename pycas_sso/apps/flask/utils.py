# SPDX-License-Identifier: BSD-3-Clause

from .backend import CASAuthenticationBackend
from .config import get_setting


def get_backend() -> CASAuthenticationBackend:
    """Retrieve the ``CASAuthenticationBackend`` for the current Flask app.

    Caches the backend instance on Flask's application context ``g``.

    Returns:
        CASAuthenticationBackend: The registered CAS authentication backend.
    """
    from flask import current_app, g

    if "pycas_sso_backend" not in g:
        g.pycass_sso_backend = current_app.extensions["pycas_sso"]
    return g.pycass_sso_backend


def proxy_ticket_required(view):
    """Decorator requiring a valid CAS proxy ticket in request headers.

    Authenticates the ticket read from ``CAS_PROXY_TICKET_HEADER``, runs any
    validators in ``CAS_VALIDATE_FUNC``, and attaches the resulting
    ``CASServiceValidateData`` to ``g.proxy_user``.

    Args:
        view (Callable): The Flask view function to protect.

    Returns:
        Callable: The wrapped view function.

    Raises:
        Forbidden: If the proxy ticket is missing, invalid, or rejected by a
            validator callback.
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