# SPDX-License-Identifier: BSD-3-Clause

from typing import Optional

from pycas_sso.cas import CASClient
from pycas_sso.schemas import CASServiceValidateData
from pycas_sso.errors import CASServiceAuthenticationFailure


from .exceptions import CASAuthenticationException


class CASAuthenticationBackend:
    """Backend for CAS authentication with Flask."""

    def __init__(self, extension, app):
        self.extension = extension

        self.CAS_ENDPOINT = app.config["CAS_ENDPOINT"]
        self.CAS_SERVICE_URL = app.config["CAS_SERVICE_URL"]
        self.CAS_LOGIN_URL = app.config["CAS_LOGIN_URL"]
        self.CAS_CLIENT_HTTPLIB = app.config["CAS_CLIENT_HTTPLIB"]
        self.CAS_CLIENT_KWARGS = app.config["CAS_CLIENT_KWARGS"]
        self.CAS_VERSION = app.config["CAS_VERSION"]
        self.CAS_PROXY_CALLBACK_URL = app.config["CAS_PROXY_CALLBACK_URL"]
        self.CAS_ALLOWED_PROXIES = app.config["CAS_ALLOWED_PROXIES"]

    # ---

    def authenticate(self, *args, ticket: str = None, **kwargs) -> Optional[CASServiceValidateData]:
        """
            Verify a CAS service ticket or a proxy ticket.
        """
        if not ticket:
            return None

        if ticket.startswith("ST-"):
            data = self._validate_service_ticket(ticket)
        elif ticket.startswith("PT-"):
            data = self._validate_proxy_ticket(ticket)
        else:
            return None

        return data


    def get_proxy_ticket(self, pgt: str, service: str) -> str:
        """
            Retrieve a proxy ticket using a PGT for `service` from CAS provider.
        """
        with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, **self.CAS_CLIENT_KWARGS
        ) as cas:
            data = cas.proxy(pgt, service)

        return data.proxy_ticket

    # ---
    
    def _validate_service_ticket(self, ticket) -> CASServiceValidateData:
        with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, **self.CAS_CLIENT_KWARGS
        ) as cas:
            try:
                data = cas.validate(ticket) if self.CAS_VERSION == 1 else cas.service_validate(
                    ticket, pgt_url = self.CAS_PROXY_CALLBACK_URL
                )
            except CASServiceAuthenticationFailure as err:
                raise CASAuthenticationException(err)

        return data


    def _validate_proxy_ticket(self, ticket) -> CASServiceValidateData:
        with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, **self.CAS_CLIENT_KWARGS
        ) as cas:
            try:
                data = cas.proxy_validate(ticket, version = self.CAS_VERSION)
            except CASServiceAuthenticationFailure as err:
                raise CASAuthenticationException(err)

        # Check if proxies are allowed for this service
        for proxy in data.proxies:
            if proxy not in self.CAS_ALLOWED_PROXIES:
                raise CASAuthenticationException(f"{proxy} is not part of allowed proxies. \
                    You must add the proxy url to `CAS_ALLOWED_PROXIES` setting.")

        return data