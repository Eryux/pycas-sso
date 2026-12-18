# SPDX-License-Identifier: BSD-3-Clause

from fastapi import Request

from pycas_sso.cas import CASClient
from pycas_sso.apps.fastapi.config import get_settings


async def get_login_url(request: Request):
    settings = get_settings(request)

    next_param = request.query_params.get(
        settings.cas_redirect_field
    )

    async with CASClient.create(
        settings.cas_endpoint, settings.cas_service_url, settings.cas_login_url,
        http_lib = settings.cas_client_http_lib, is_async = True, **settings.cas_client_kwargs
    ) as cas:
        if next_param:
            login_url = cas.login_form_url(extra_params = {
                settings.cas_redirect_field: next_param
            })
        else:
            login_url = cas.login_form_url()

    return login_url


async def get_logout_url(request: Request):
    settings = get_settings(request)

    async with CASClient.create(
        settings.cas_endpoint, settings.cas_service_url, settings.cas_login_url,
        http_lib = settings.cas_client_http_lib, is_async = True, **settings.cas_client_kwargs
    ) as cas:
        return cas.logout_url(service = settings.cas_logout_redirect_url)