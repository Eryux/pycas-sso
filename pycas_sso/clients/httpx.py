# SPDX-License-Identifier: BSD-3-Clause

import httpx

from .httpx_core import CASClientBaseHTTPX


class CASClient_Httpx(CASClientBaseHTTPX):
    """CASClient implementation using the httpx library."""

    def __init__(self, provider: str, service_url: str, callback_url: str, is_async:bool = False, **kwargs):
        super(CASClient_Httpx, self).__init__(provider, service_url, callback_url, is_async)
        self.http = httpx.AsyncClient(**kwargs) if self.is_async else httpx.Client(**kwargs)