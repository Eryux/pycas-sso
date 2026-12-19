# SPDX-License-Identifier: BSD-3-Clause

from django.apps import AppConfig


class PyCAS_SSOConfig(AppConfig):
    """Django application configuration for PyCAS-SSO."""

    name = "pycas_sso.apps.django"

    label = "pycas_sso"

    verbose_name = "PyCAS-SSO"