from typing import Tuple

from rest_framework.authentication import BaseAuthentication
from rest_framework import exceptions

from django.contrib import auth
from django.http import HttpRequest

from pycas_sso.apps.django.config import get_from_settings


class CASProxyTicketAuthentication(BaseAuthentication):
    """DRF authentication class using a CAS proxy ticket in request headers.

    Reads the ticket from the header defined by the ``CAS_PROXY_TICKET_HEADER``
    Django setting (``X-CAS-Ticket`` by default).
    """

    def __init__(self):
        """Initialize the authenticator with CAS settings from Django."""
        super().__init__()
        self.CAS_ERROR_MSG = get_from_settings("CAS_ERROR_MSG")
        self.CAS_PROXY_TICKET_HEADER = get_from_settings("CAS_PROXY_TICKET_HEADER")


    def authenticate(self, request: HttpRequest) -> Tuple | None:
        """Authenticate the request using a CAS proxy ticket header.

        Args:
            request (HttpRequest): The incoming Django/DRF request.

        Returns:
            Tuple | None: A ``(user, None)`` tuple on success, or ``None`` if
                the proxy ticket header is absent.

        Raises:
            AuthenticationFailed: If the ticket does not start with ``PT-`` or
                Django authentication fails.
        """
        ticket = request.headers.get(self.CAS_PROXY_TICKET_HEADER)

        if ticket is None:
            return None

        if not ticket.startswith("PT-"):
            raise exceptions.AuthenticationFailed('Invalid header for CAS Proxy Ticket. Ticket should start with "PT-".')

        user = auth.authenticate(request, ticket = ticket)
        if user is None:
            raise exceptions.AuthenticationFailed(self.CAS_ERROR_MSG)

        return (user, None)


    def authenticate_header(self, request: HttpRequest):
        """Return the header name used for CAS proxy ticket authentication.

        Args:
            request (HttpRequest): The incoming Django/DRF request.

        Returns:
            str: The configured ``CAS_PROXY_TICKET_HEADER`` name.
        """
        return self.CAS_PROXY_TICKET_HEADER