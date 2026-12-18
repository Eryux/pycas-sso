# SPDX-License-Identifier: BSD-3-Clause

from fastapi import FastAPI

from .config import CASSettings
from .deps import get_settings


__all__ = ["setup_pycas", "CASSettings", "get_settings"]


def setup_pycas(app: FastAPI, settings: CASSettings | None = None):
    """Attach PyCAS-SSO settings to a FastAPI application instance.

    Args:
        app (FastAPI): The FastAPI application to configure.
        settings (CASSettings | None, optional): Custom ``CASSettings``
            instance. When ``None``, a default ``CASSettings()`` is created.
    """
    if settings is None:
        settings = CASSettings()
    app.state.pycas_settings = settings