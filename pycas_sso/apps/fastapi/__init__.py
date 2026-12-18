# SPDX-License-Identifier: BSD-3-Clause

from fastapi import FastAPI

from .config import CASSettings
from .deps import get_settings


__all__ = ["setup_pycas", "CASSettings", "get_settings"]


def setup_pycas(app: FastAPI, settings: CASSettings | None = None):
    if settings is None:
        settings = CASSettings()
    app.state.pycas_settings = settings