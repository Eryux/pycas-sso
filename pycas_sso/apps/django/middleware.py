# SPDX-License-Identifier: BSD-3-Clause

from asgiref.sync import markcoroutinefunction
from inspect import iscoroutinefunction

from django.contrib import auth
from django.http import HttpRequest, HttpResponseForbidden

from .config import get_from_settings


class CASProxyMiddleware:
    """
        Authenticate user by CAS Proxy Ticket provided in request headers.
    """

    sync_capable = True

    async_capable = True


    def __init__(self, get_response):
        self.CAS_ERROR_MSG = get_from_settings("CAS_ERROR_MSG")
        self.CAS_PROXY_TICKET_HEADER = get_from_settings("CAS_PROXY_TICKET_HEADER")

        self.get_response = get_response

        self.is_async = iscoroutinefunction(get_response)
        if self.is_async:
            markcoroutinefunction(self)


    def __call__(self, request: HttpRequest):
        if self.is_async:
            return self.__acall__(request)

        ticket = request.headers.get(self.CAS_PROXY_TICKET_HEADER)
        
        if ticket:
            user = auth.authenticate(request, ticket = ticket)
            if user is None:
                return HttpResponseForbidden(self.CAS_ERROR_MSG)
            request.user = user

        return self.get_response(request)


    async def __acall__(self, request: HttpRequest):
        ticket = request.headers.get(self.CAS_PROXY_TICKET_HEADER)
                
        if ticket:
            user = await auth.aauthenticate(request, ticket = ticket)
            if user is None:
                return HttpResponseForbidden(self.CAS_ERROR_MSG)
            request.user = user

        return await self.get_response(request)