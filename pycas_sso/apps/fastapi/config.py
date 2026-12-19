# SPDX-License-Identifier: BSD-3-Clause

from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict
from fastapi.requests import HTTPConnection


class CASSettings(BaseSettings):
    """Pydantic settings model configuring the FastAPI CAS integration.

    Values can be loaded from environment variables or a ``.env`` file.
    """

    model_config = SettingsConfigDict(
        env_file = ".env",
        env_file_encoding = "utf-8",
        extra = "ignore"
    )

    # CAS provider URL
    cas_endpoint: str = ""

    # FQDN of the login view from your application.
    # This field is passed as a service argument when redirecting user to
    # the CAS login page. It must be authorized by CAS provider.
    cas_service_url: str = ""

    # FQDN of the page where user will be redirected after logged to CAS.
    # This is the page that will receive the CAS service ticket.
    cas_login_url: str = ""

    # HTTP client library used by PyCAS-SSO. If `default` is specified, it will select
    # the first compatible library installed otherwise choose between httpx or httpx2.
    cas_client_http_lib: str = "httpx2"

    # HTTP client additional parameters passed during initialization.
    # This is useful to set the request timeout or other option. Available options are
    # specific to the HTTP client.
    cas_client_kwargs: dict[str, Any] = {}

    # CAS protocol version
    # Can be: 1,2 or 3. This integration does not support SAML/CAS.
    cas_version: int = 2

    # Query parameter where the page to redirect the user after log in is stored
    cas_redirect_field: str = "next"

    # Default page URL to redirect user after log out.
    cas_logout_redirect_url: str = ""

    # List of allowed services to use proxy ticket for user authentication.
    cas_allowed_proxies: list[str] = []

    # FQDN of the page CAS provider will send the proxy granting ticket to the
    # application after user log in. If the value is set to None, PGT will not be
    # asked to CAS provider.
    cas_proxy_callback_url: str | None = None

    # Header attribute name that contain proxy ticket used by `CASProxyAuthentication`
    # to authenticate user.
    cas_proxy_ticket_header: str = "X-CAS-Ticket"


def get_settings(request: HTTPConnection) -> CASSettings:
    """Retrieve the ``CASSettings`` instance stored on the FastAPI app state.

    Args:
        request (HTTPConnection): The incoming FastAPI request or WebSocket
            connection.

    Returns:
        CASSettings: The CAS configuration attached to ``request.app.state``.
    """
    return request.app.state.pycas_settings