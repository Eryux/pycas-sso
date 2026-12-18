# SPDX-License-Identifier: BSD-3-Clause

from fastapi import Request

from pycas_sso.cas import CASClient
from pycas_sso.apps.fastapi.config import get_settings

async def get_proxy_ticket(request: Request, pgt: str, service: str) -> str:
    """Retrieve a proxy ticket from the CAS server for a target service.

    Args:
        request (Request): The incoming FastAPI request.
        pgt (str): Valid proxy-granting ticket identifier.
        service (str): Target service URL for which to obtain a proxy ticket.

    Returns:
        str: The issued CAS proxy ticket.
    """
    settings = get_settings(request)

    async with CASClient.create(
        settings.cas_endpoint, settings.cas_service_url, settings.cas_login_url,
        http_lib = settings.cas_client_http_lib, is_async = True, **settings.cas_client_kwargs
    ) as cas:
        data = await cas.aproxy(pgt, service)

    return data.proxy_ticket