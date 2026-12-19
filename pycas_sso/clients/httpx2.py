# SPDX-License-Identifier: BSD-3-Clause

import httpx2

from .httpx_core import CASClientBaseHTTPX


class CASClient_Httpx2(CASClientBaseHTTPX):
    """CASClient implementation using the httpx2 library."""

    def __init__(self, provider: str, service_url: str, callback_url: str, is_async:bool = False, **kwargs):
        super(CASClient_Httpx2, self).__init__(provider, service_url, callback_url, is_async)
        self.http = httpx2.AsyncClient(**kwargs) if self.is_async else httpx2.Client(**kwargs)