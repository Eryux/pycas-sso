from typing import Tuple

from rest_framework.authentication import BaseAuthentication
from rest_framework import exceptions

from django.contrib import auth
from django.http import HttpRequest

from pycas_sso.apps.django.config import get_from_settings


class CASProxyTicketAuthentication(BaseAuthentication):
    """
        Authentication with a CAS Proxy Ticket in the request header
        defined by `CAS_PROXY_TICKET_HEADER` setting (X-CAS-Ticket by default).
    """

    def __init__(self):
        super().__init__()
        self.CAS_ERROR_MSG = get_from_settings("CAS_ERROR_MSG")
        self.CAS_PROXY_TICKET_HEADER = get_from_settings("CAS_PROXY_TICKET_HEADER")


    def authenticate(self, request: HttpRequest) -> Tuple | None:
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
        return self.CAS_PROXY_TICKET_HEADER