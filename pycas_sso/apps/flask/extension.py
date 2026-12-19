# SPDX-License-Identifier: BSD-3-Clause

from .config import CAS_DEFAULT_SETTINGS
from .backend import CASAuthenticationBackend


class CASAuthentication:
    """Flask extension integrating CAS authentication and blueprint routes."""

    def __init__(self, app = None):
        """Initialize the extension, optionally binding it to a Flask app.

        Args:
            app (Flask, optional): Flask application instance to initialize
                immediately. Defaults to None.
        """
        if app is not None:
            self.init_app(app)


    def init_app(self, app, route_prefix = "/auth/cas", **kwargs):
        """Register default settings, backend, and CAS blueprint on ``app``.

        Args:
            app (Flask): The Flask application to configure.
            route_prefix (str, optional): URL prefix for registering the CAS
                blueprint. Defaults to ``"/auth/cas"``.
            **kwargs: Extra keyword arguments (reserved for future use).
        """
        for option, value in CAS_DEFAULT_SETTINGS.items():
            app.config.setdefault(option, value)

        # Register CAS backend
        backend = CASAuthenticationBackend(self, app)
        app.extensions["pycas_sso"] = backend

        # Register views
        from .views import bp
        app.register_blueprint(bp, url_prefix = route_prefix)
