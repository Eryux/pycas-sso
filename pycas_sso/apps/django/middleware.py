# SPDX-License-Identifier: BSD-3-Clause

from asgiref.sync import markcoroutinefunction
from inspect import iscoroutinefunction

from django.contrib import auth
from django.http import HttpRequest, HttpResponseForbidden

from .config import get_from_settings


class CASProxyMiddleware:
    """Authenticate users from a CAS proxy ticket provided in request headers.

    Supports both synchronous and asynchronous Django middleware stacks.
    """

    sync_capable = True

    async_capable = True


    def __init__(self, get_response):
        """Initialize the middleware with CAS settings and the next handler.

        Args:
            get_response (Callable): The next middleware or view callable in
                the Django request/response chain.
        """
        self.CAS_ERROR_MSG = get_from_settings("CAS_ERROR_MSG")
        self.CAS_PROXY_TICKET_HEADER = get_from_settings("CAS_PROXY_TICKET_HEADER")

        self.get_response = get_response

        self.is_async = iscoroutinefunction(get_response)
        if self.is_async:
            markcoroutinefunction(self)


    def __call__(self, request: HttpRequest):
        """Process an incoming request and authenticate via CAS proxy ticket.

        If the configured proxy ticket header is present, the ticket is
        authenticated via Django's authentication backends. Delegates to
        ``__acall__`` when running in an async context.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            HttpResponse: The downstream response, or ``HttpResponseForbidden``
                if proxy ticket authentication fails.
        """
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
        """Asynchronously process an incoming request and authenticate via proxy ticket.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            HttpResponse: The downstream response, or ``HttpResponseForbidden``
                if proxy ticket authentication fails.
        """
        ticket = request.headers.get(self.CAS_PROXY_TICKET_HEADER)
                
        if ticket:
            user = await auth.aauthenticate(request, ticket = ticket)
            if user is None:
                return HttpResponseForbidden(self.CAS_ERROR_MSG)
            request.user = user

        return await self.get_response(request)