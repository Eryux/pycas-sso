# SPDX-License-Identifier: BSD-3-Clause

from .config import CAS_DEFAULT_SETTINGS
from .backend import CASAuthenticationBackend


class CASAuthentication:
    """Flask extension for CAS authentication."""

    def __init__(self, app = None):
        if app is not None:
            self.init_app(app)


    def init_app(self, app, route_prefix = "/auth/cas", **kwargs):
        for option, value in CAS_DEFAULT_SETTINGS.items():
            app.config.setdefault(option, value)

        # Register CAS backend
        backend = CASAuthenticationBackend(self, app)
        app.extensions["pycas_sso"] = backend

        # Register views
        from .views import bp
        app.register_blueprint(bp, url_prefix = route_prefix)
