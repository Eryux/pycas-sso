# SPDX-License-Identifier: BSD-3-Clause

from fastapi import Request

from pycas_sso.cas import CASClient
from pycas_sso.apps.fastapi.config import get_settings

async def get_proxy_ticket(request: Request, pgt: str, service: str) -> str:
    """
    Retrieve a proxy ticket from CAS provider using a PGT for a service.
    """
    settings = get_settings(request)

    async with CASClient.create(
        settings.cas_endpoint, settings.cas_service_url, settings.cas_login_url,
        http_lib = settings.cas_client_http_lib, is_async = True, **settings.cas_client_kwargs
    ) as cas:
        data = await cas.aproxy(pgt, service)

    return data.proxy_ticket