# SPDX-License-Identifier: BSD-3-Clause

from asgiref.sync import sync_to_async

from django.contrib import auth
from django.http import HttpResponse, HttpResponseRedirect, HttpResponseBadRequest
from django.views import View
from django.contrib import messages
from django.shortcuts import resolve_url
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings

from pycas_sso.cas import CASClient
from pycas_sso.schemas import CASServiceValidateData

from .model import CASUserProxy
from .config import get_from_settings


class CASBaseView(View):
    """Base Django view that loads CAS settings during request setup."""

    def setup(self, request, *args, **kwargs):
        """Initialize CAS configuration attributes from Django settings.

        Args:
            request (HttpRequest): The incoming Django HTTP request.
            *args: Positional arguments passed to the view.
            **kwargs: Keyword arguments passed to the view.
        """
        super().setup(request, *args, **kwargs)
        self.CAS_ENDPOINT = get_from_settings("CAS_ENDPOINT")
        self.CAS_SERVICE_URL = get_from_settings("CAS_SERVICE_URL")
        self.CAS_LOGIN_URL = get_from_settings("CAS_LOGIN_URL")
        self.CAS_CLIENT_HTTPLIB = get_from_settings("CAS_CLIENT_HTTPLIB")
        self.CAS_CLIENT_KWARGS = get_from_settings("CAS_CLIENT_KWARGS")
        self.CAS_REDIRECT_FIELD = get_from_settings("CAS_REDIRECT_FIELD")
        self.CAS_ERROR_MSG = get_from_settings("CAS_ERROR_MSG")
        self.CAS_REDIRECT_HTTPS_ONLY = get_from_settings("CAS_REDIRECT_HTTPS_ONLY")
        self.CAS_PROXY_CALLBACK_URL = get_from_settings("CAS_PROXY_CALLBACK_URL")
        self.CAS_PROXY_SESSION_FIELD = get_from_settings("CAS_PROXY_SESSION_FIELD")
        self.CAS_LOGIN_REDIRECT_URL = get_from_settings("CAS_LOGIN_REDIRECT_URL")
        self.CAS_LOGOUT_REDIRECT_URL = get_from_settings("CAS_LOGOUT_REDIRECT_URL")
        self.CAS_ERROR_REDIRECT_URL = get_from_settings("CAS_ERROR_REDIRECT_URL")


    def is_user_authenticated(self, request):
        """Return whether the request has an authenticated user.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            bool: ``True`` if the user is authenticated, ``False`` otherwise.
        """
        return request.user and request.user.is_authenticated


    async def ais_user_authenticated(self, request):
        """Asynchronously return whether the request has an authenticated user.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            bool: ``True`` if the user is authenticated, ``False`` otherwise.
        """
        user = await request.auser()
        return user and user.is_authenticated

# ---

class CASLoginView(CASBaseView):
    """Django view used to log in user using CASAuthenticationBackend."""

    http_method_names = ["get"]

    def get(self, request):
        """Handle GET requests for CAS login and ticket callback.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            HttpResponseRedirect: Redirect to the next URL, error URL, or CAS
                login form.
        """
        if self.is_user_authenticated(request):
            # User already logged
            return HttpResponseRedirect(self.get_redirect_url(request))
        
        if ticket := request.GET.get("ticket", None):
            # Verify user ticket
            validation_data = CASServiceValidateData(None, "")
            user = auth.authenticate(
                request,
                ticket = ticket,
                validation_data = validation_data
            )

            if user:
                # Authentication succeed, log-in user
                auth.login(request, user)

                # Set and save user PGT
                if self.CAS_PROXY_CALLBACK_URL and validation_data.proxy_granting_ticket is not None:
                    self.set_user_proxy(request, user, validation_data)

                return HttpResponseRedirect(self.get_redirect_url(request))
            
            # Authentication failed. Causes can be:
            # - No user found matching CAS user
            # - User doesn't pass the test in validate method from a custom back-end
            # - User can't authenticate (is_active = False)
            messages.error(request, self.CAS_ERROR_MSG)
            return HttpResponseRedirect(
                resolve_url(self.CAS_ERROR_REDIRECT_URL)
            )

        # Store redirect after login url in session
        # CAS backend not always return next argument after user log in
        next_url = request.GET.get(self.CAS_REDIRECT_FIELD, None)
        if next_url:
            request.session["_login_next"] = next_url
        
        # Redirect guest to CAS login form
        with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, **self.CAS_CLIENT_KWARGS
        ) as cas:
            return HttpResponseRedirect(self.get_login_url(request, cas))

    # ---

    def get_redirect_url(self, request):
        """Determine the safe post-login redirect URL.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            str: A validated redirect URL or ``CAS_LOGIN_REDIRECT_URL``.
        """
        next_url = request.GET.get(
            self.CAS_REDIRECT_FIELD, request.session.get("_login_next", None)
        )
        if next_url:
            if url_has_allowed_host_and_scheme(next_url, settings.ALLOWED_HOSTS, self.CAS_REDIRECT_HTTPS_ONLY):
                return next_url
        return resolve_url(self.CAS_LOGIN_REDIRECT_URL)


    def get_login_url(self, request, client):
        """Build the CAS login form URL, forwarding the redirect parameter.

        Args:
            request (HttpRequest): The incoming Django HTTP request.
            client (CASClientBase): CAS client instance used to build the URL.

        Returns:
            str: The CAS login form URL.
        """
        next_url = request.GET.get(self.CAS_REDIRECT_FIELD, None)
        if next_url:
            return client.login_form_url(extra_params = {
                self.CAS_REDIRECT_FIELD: next_url
            })
        return client.login_form_url()


    def set_user_proxy(self, request, user, validation_data):
        """Persist the user's proxy-granting ticket and store its ID in session.

        Args:
            request (HttpRequest): The incoming Django HTTP request.
            user (User): The authenticated Django user.
            validation_data (CASServiceValidateData): Validation data holding
                the proxy-granting ticket IOU.
        """
        user_proxy = CASUserProxy.objects.save_proxy_granting_ticket(
            user,
            validation_data.proxy_granting_ticket
        )

        request.session[self.CAS_PROXY_SESSION_FIELD] = user_proxy.pk


class CASLoginViewAsync(CASLoginView):
    """Same as `CASLoginView` but in an async context."""

    async def get(self, request):
        """Asynchronously handle GET requests for CAS login and callback.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            HttpResponseRedirect: Redirect to the next URL, error URL, or CAS
                login form.
        """
        if await self.ais_user_authenticated(request):
            return HttpResponseRedirect(self.get_redirect_url(request))
        
        if ticket := request.GET.get("ticket", None):
            validation_data = CASServiceValidateData(None, "")
            user = await auth.aauthenticate(
                request,
                ticket = ticket,
                validation_data = validation_data
            )

            if user:
                await auth.alogin(request, user)

                # Set and save user PGT
                if self.CAS_PROXY_CALLBACK_URL and validation_data.proxy_granting_ticket is not None:
                    await self.set_user_proxy(request, user, validation_data)

                return HttpResponseRedirect(self.get_redirect_url(request))
            
            messages.error(request, self.CAS_ERROR_MSG)
            return HttpResponseRedirect(
                resolve_url(self.CAS_ERROR_REDIRECT_URL)
            )
        
        next_url = request.GET.get(self.CAS_REDIRECT_FIELD, None)
        if next_url:
            await request.session.aset("_login_next", next_url)

        async with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, is_async = True, **self.CAS_CLIENT_KWARGS
        ) as cas:
            return HttpResponseRedirect(self.get_login_url(request, cas))

    
    async def set_user_proxy(self, request, user, validation_data):
        """Asynchronously persist the user's proxy-granting ticket in session.

        Args:
            request (HttpRequest): The incoming Django HTTP request.
            user (User): The authenticated Django user.
            validation_data (CASServiceValidateData): Validation data holding
                the proxy-granting ticket IOU.
        """
        user_proxy = await CASUserProxy.objects.asave_proxy_granting_ticket(
            user,
            validation_data.proxy_granting_ticket
        )

        await request.session.aset(self.CAS_PROXY_SESSION_FIELD, user_proxy.pk)

# ---

class CASLogoutView(CASBaseView):
    """Django view used to log out the user using CAS."""

    http_method_names = ["get"]

    def get(self, request):
        """Handle GET requests to clear the PGT, log out, and redirect to CAS.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            HttpResponseRedirect: Redirect to the CAS logout URL.
        """
        # Remove PGT attached to user from database
        if self.is_user_authenticated(request):
            user_proxy_id = request.session.get(self.CAS_PROXY_SESSION_FIELD, None)
            if user_proxy_id:
                self.clear_user_proxy(request, user_proxy_id)
        
        # Log out the user from the application
        auth.logout(request)

        # Redirect user to CAS logout page
        with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, **self.CAS_CLIENT_KWARGS
        ) as cas:
            return HttpResponseRedirect(cas.logout_url(service = self.CAS_LOGOUT_REDIRECT_URL))


    def clear_user_proxy(self, request, user_proxy_id):
        """Delete the stored ``CASUserProxy`` record for the current user.

        Args:
            request (HttpRequest): The incoming Django HTTP request.
            user_proxy_id (int): Primary key of the ``CASUserProxy`` record.
        """
        CASUserProxy.objects.filter(
            pk = user_proxy_id,
            user = request.user
        ).delete()



class CASLogoutViewAsync(CASLogoutView):
    """Same as `CASLogoutView` but in an async context."""

    async def get(self, request):
        """Asynchronously handle GET requests to log out and redirect to CAS.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            HttpResponseRedirect: Redirect to the CAS logout URL.
        """
        # Remove PGT attached to user from database
        if await self.ais_user_authenticated(request):
            user_proxy_id = await request.session.aget(self.CAS_PROXY_SESSION_FIELD, None)
            if user_proxy_id:
                await self.clear_user_proxy(request, user_proxy_id)

        # Log out the user from the application
        await sync_to_async(auth.logout)(request)

        # Redirect user to CAS logout page
        async with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, is_async = True, **self.CAS_CLIENT_KWARGS
        ) as cas:
            return HttpResponseRedirect(cas.logout_url(service = self.CAS_LOGOUT_REDIRECT_URL))


    async def clear_user_proxy(self, request, user_proxy_id):
        """Asynchronously delete the ``CASUserProxy`` record for the user.

        Args:
            request (HttpRequest): The incoming Django HTTP request.
            user_proxy_id (int): Primary key of the ``CASUserProxy`` record.
        """
        await CASUserProxy.objects.filter(
            pk = user_proxy_id,
            user = await request.auser()
        ).adelete()

# ---

class CASProxyCallbackView(CASBaseView):
    """Retrieve pgtIou and pgtId from URL and save them in database."""

    def get(self, request):
        """Handle CAS proxy callback requests by storing ``pgtIou`` and ``pgtId``.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            HttpResponse: Empty 200 response on success, or
                ``HttpResponseBadRequest`` if required parameters are missing.
        """
        pgt_iou = request.GET.get("pgtIou")
        if not pgt_iou:
            return HttpResponseBadRequest("Parameter `pgtIou` is missing.")
        
        pgt_id = request.GET.get("pgtId")
        if not pgt_id:
            return HttpResponseBadRequest("Parameter `pgtId` is missing.")

        try:
            user_proxy = CASUserProxy.objects.get(pgt_iou = pgt_iou)
        except CASUserProxy.DoesNotExist:
            user_proxy = CASUserProxy(pgt_iou = pgt_iou)

        user_proxy.pgt_id = pgt_id
        user_proxy.save()

        return HttpResponse()


class CASProxyCallbackViewAsync(CASProxyCallbackView):
    """Same as `CASProxyCallbackView` but in an async context."""

    async def get(self, request):
        """Asynchronously handle CAS proxy callback requests.

        Args:
            request (HttpRequest): The incoming Django HTTP request.

        Returns:
            HttpResponse: Empty 200 response on success, or
                ``HttpResponseBadRequest`` if required parameters are missing.
        """
        pgt_iou = request.GET.get("pgtIou")
        if not pgt_iou:
            return HttpResponseBadRequest("Parameter `pgtIou` is missing.")
        
        pgt_id = request.GET.get("pgtId")
        if not pgt_id:
            return HttpResponseBadRequest("Parameter `pgtId` is missing.")

        try:
            user_proxy = await CASUserProxy.objects.aget(pgt_iou = pgt_iou)
        except CASUserProxy.DoesNotExist:
            user_proxy = CASUserProxy(pgt_iou = pgt_iou)

        user_proxy.pgt_id = pgt_id
        await user_proxy.asave()

        return HttpResponse()