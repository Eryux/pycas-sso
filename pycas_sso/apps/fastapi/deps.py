# SPDX-License-Identifier: BSD-3-Clause

from typing import Any

from starlette.status import HTTP_401_UNAUTHORIZED

from fastapi.exceptions import HTTPException
from fastapi.requests import HTTPConnection
from fastapi.security.base import SecurityBase
from fastapi.openapi.models import HTTPBase as HTTPBaseModel

from pydantic import BaseModel

from pycas_sso.cas import CASClient
from pycas_sso.schemas import CASServiceValidateData
from pycas_sso.errors import CASServiceAuthenticationFailure

from pycas_sso.apps.fastapi.config import get_settings


class CASAuthenticatedUser(BaseModel):
    """
    Contain user data received from CAS provider.
    """

    username: str

    pgt_iou: str | None = None

    attrs: dict[str, Any] = {}

    proxies: list[str] | None = None


    @classmethod
    def from_data(cls, data: CASServiceValidateData) -> 'CASAuthenticatedUser':
        return cls.model_validate({
            'username': data.username,
            'pgt_iou': data.proxy_granting_ticket,
            'attrs': data.attrs,
            'proxies': data.proxies
        })


class CASBaseAuthentication(SecurityBase):

    def __init__(self, *, scheme: str, scheme_name: str | None = None, 
        description: str | None = None, auto_error: bool = True):
        pass


    def _authentication_error(self, message: str) -> HTTPException:
        return HTTPException(
            status_code = HTTP_401_UNAUTHORIZED,
            detail = message
        )


class CASServiceAuthentication(CASBaseAuthentication):
    """
    Verify a CAS service ticket in URL `ticket` query parameter, then
    return CAS user data provided by CAS provider in a CASAuthenticatedUser
    model.
    """

    def __init__(self, *,
        scheme_name: str | None = None, 
        description: str | None = None,
        auto_error: bool = True
    ):
        self.model = HTTPBaseModel(scheme = 'cas_service_ticket', description = description)
        self.scheme_name = scheme_name or self.__class__.__name__
        self.auto_error = auto_error

        super().__init__(
            scheme = self.model.scheme,
            scheme_name = scheme_name,
            description = description,
            auto_error = auto_error
        )


    async def __call__(self, request: HTTPConnection, ticket: str = "") -> CASAuthenticatedUser:
        settings = get_settings(request)

        if not ticket.startswith("ST-"):
            raise self._authentication_error("ticket parameter must be a valid service ticket.")

        async with CASClient.create(
            settings.cas_endpoint, settings.cas_service_url, settings.cas_login_url,
            http_lib = settings.cas_client_http_lib, is_async = True, **settings.cas_client_kwargs
        ) as cas:
            try:
                if settings.cas_version == 1:
                    data = await cas.avalidate(ticket)
                else:
                    data =  await cas.aservice_validate(
                        ticket, pgt_url = settings.cas_proxy_callback_url
                    )
            except CASServiceAuthenticationFailure as err:
                raise self._authentication_error(str(err))

        return CASAuthenticatedUser.from_data(data)


class CASProxyAuthentication(CASBaseAuthentication):
    """
    Verify a CAS proxy ticket in header defined by 
    `CASSettings.cas_proxy_ticket_header`, then return CAS user data provided 
    by CAS provider in a CASAuthenticatedUser model.
    """

    def __init__(self, *,
        scheme_name: str | None = None, 
        description: str | None = None,
        auto_error: bool = True
    ):
        self.model = HTTPBaseModel(scheme = 'cas_proxy_ticket', description = description)
        self.scheme_name = scheme_name or self.__class__.__name__
        self.auto_error = auto_error
        
        super().__init__(
            scheme = self.model.scheme,
            scheme_name = scheme_name,
            description = description,
            auto_error = auto_error
        )


    async def __call__(self, request: HTTPConnection) -> CASAuthenticatedUser:
        settings = get_settings(request)

        ticket = request.headers.get(settings.cas_proxy_ticket_header)

        if not ticket or not ticket.startswith("PT-"):
            raise self._authentication_error(
                f"{settings.cas_proxy_ticket_header} header must be a valid proxy ticket."
            )

        async with CASClient.create(
            settings.cas_endpoint, settings.cas_service_url, settings.cas_login_url,
            http_lib = settings.cas_client_http_lib, is_async = True, **settings.cas_client_kwargs
        ) as cas:
            try:
                data = await cas.aproxy_validate(ticket, version = self.CAS_VERSION)
            except CASServiceAuthenticationFailure as err:
                raise self._authentication_error(str(err))

        # Check if proxies are allowed for this service
        for proxy in data.proxies:
            if proxy not in settings.cas_allowed_proxies:
                raise self._authentication_error(f"{proxy} is not part of allowed proxies. \
                    You must add the proxy url to `CASSettings.cas_allowed_proxies`.")

        return CASAuthenticatedUser.from_data(data)