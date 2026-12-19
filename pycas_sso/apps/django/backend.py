# SPDX-License-Identifier: BSD-3-Clause

from typing import Optional

from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
from django.contrib.auth.backends import ModelBackend
from django.core.exceptions import SuspiciousOperation
from django.http import HttpRequest

from pycas_sso.cas import CASClient
from pycas_sso.schemas import CASServiceValidateData
from pycas_sso.errors import CASServiceAuthenticationFailure

from .config import get_from_settings


class CASAuthenticationBackend(ModelBackend):
    """Django authentication backend for CAS service and proxy tickets."""

    def __init__(self, *args, **kwargs):
        """Initialize the backend by loading CAS configuration from settings.

        Args:
            *args: Extra positional arguments (unused).
            **kwargs: Extra keyword arguments (unused).
        """
        self.CAS_ENDPOINT = get_from_settings("CAS_ENDPOINT")
        self.CAS_SERVICE_URL = get_from_settings("CAS_SERVICE_URL")
        self.CAS_LOGIN_URL = get_from_settings("CAS_LOGIN_URL")
        self.CAS_CLIENT_HTTPLIB = get_from_settings("CAS_CLIENT_HTTPLIB")
        self.CAS_CLIENT_KWARGS = get_from_settings("CAS_CLIENT_KWARGS")
        self.CAS_VERSION = get_from_settings("CAS_VERSION")
        self.CAS_CREATE_USER = get_from_settings("CAS_CREATE_USER")
        self.CAS_UPDATE_USER = get_from_settings("CAS_UPDATE_USER")
        self.CAS_USERMODEL_FIELD = get_from_settings("CAS_USERMODEL_FIELD")
        self.CAS_MATCH_FIELD_ATTR = get_from_settings("CAS_MATCH_FIELD_ATTR")
        self.CAS_MAP_USERDATA = get_from_settings("CAS_MAP_USERDATA")
        self.CAS_PROXY_CALLBACK_URL = get_from_settings("CAS_PROXY_CALLBACK_URL")
        self.CAS_ALLOWED_PROXIES = get_from_settings("CAS_ALLOWED_PROXIES")

        self.UserModel = get_user_model()

    # ---

    def authenticate(self, request: HttpRequest, *args, ticket: str = None, validation_data: CASServiceValidateData = None, **kwargs) -> Optional[User]:
        """Authenticate a user using a CAS service or proxy ticket.

        See https://docs.djangoproject.com/en/6.1/topics/auth/customizing/

        Args:
            request (HttpRequest): The incoming Django HTTP request.
            *args: Extra positional arguments.
            ticket (str, optional): CAS service ticket (``ST-``) or proxy
                ticket (``PT-``). Defaults to None.
            validation_data (CASServiceValidateData, optional): Optional target
                object populated with validation data on success. Defaults to
                None.
            **kwargs: Extra keyword arguments.

        Returns:
            Optional[User]: The authenticated user, or ``None`` if
                authentication fails.
        """
        if request is None or not ticket:
            return None

        if ticket.startswith("ST-"):
            data = self._validate_service_ticket(ticket)
        elif ticket.startswith("PT-"):
            data = self._validate_proxy_ticket(ticket)
        else:
            return None

        user = self._get_user_from_cas(data)

        if not user:
            return None

        if user is not None and validation_data is not None:
            self._set_validation_data(data, validation_data)

        return user


    async def aauthenticate(self, request: HttpRequest, *args, ticket: str = None, validation_data: CASServiceValidateData = None, **kwargs) -> Optional[User]:
        """Asynchronously authenticate a user using a CAS service or proxy ticket.

        Args:
            request (HttpRequest): The incoming Django HTTP request.
            *args: Extra positional arguments.
            ticket (str, optional): CAS service ticket (``ST-``) or proxy
                ticket (``PT-``). Defaults to None.
            validation_data (CASServiceValidateData, optional): Optional target
                object populated with validation data on success. Defaults to
                None.
            **kwargs: Extra keyword arguments.

        Returns:
            Optional[User]: The authenticated user, or ``None`` if
                authentication fails.
        """
        if request is None or not ticket:
            return None

        if ticket.startswith("ST-"):
            data = await self._avalidate_service_ticket(ticket)
        elif ticket.startswith("PT-"):
            data = await self._avalidate_proxy_ticket(ticket)
        else:
            return None

        user = await self._aget_user_from_cas(data)

        if user is not None and validation_data is not None:
            self._set_validation_data(data, validation_data)

        return user

    # ---
    
    def _validate_service_ticket(self, ticket) -> CASServiceValidateData:
        """Validate a CAS service ticket against the configured CAS server.

        Args:
            ticket (str): The CAS service ticket to validate.

        Returns:
            CASServiceValidateData: The parsed validation response.

        Raises:
            SuspiciousOperation: If CAS rejects the service ticket.
        """
        with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, **self.CAS_CLIENT_KWARGS
        ) as cas:
            try:
                data = cas.validate(ticket) if self.CAS_VERSION == 1 else cas.service_validate(
                    ticket, pgt_url = self.CAS_PROXY_CALLBACK_URL, version = self.CAS_VERSION
                )
            except CASServiceAuthenticationFailure as err:
                raise SuspiciousOperation(err)

        return data


    async def _avalidate_service_ticket(self, ticket) -> CASServiceValidateData:
        """Asynchronously validate a CAS service ticket.

        Args:
            ticket (str): The CAS service ticket to validate.

        Returns:
            CASServiceValidateData: The parsed validation response.

        Raises:
            SuspiciousOperation: If CAS rejects the service ticket.
        """
        async with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, is_async = True, **self.CAS_CLIENT_KWARGS
        ) as cas:
            try:
                data = await cas.avalidate(ticket) if self.CAS_VERSION == 1 else await cas.aservice_validate(
                    ticket, pgt_url = self.CAS_PROXY_CALLBACK_URL, version = self.CAS_VERSION
                )
            except CASServiceAuthenticationFailure as err:
                raise SuspiciousOperation(err)

        return data


    def _validate_proxy_ticket(self, ticket) -> CASServiceValidateData:
        """Validate a CAS proxy ticket and verify allowed proxies.

        Args:
            ticket (str): The CAS proxy ticket to validate.

        Returns:
            CASServiceValidateData: The parsed validation response.

        Raises:
            SuspiciousOperation: If validation fails or a proxy is not in
                ``CAS_ALLOWED_PROXIES``.
        """
        with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, **self.CAS_CLIENT_KWARGS
        ) as cas:
            try:
                data = cas.proxy_validate(ticket, version = self.CAS_VERSION)
            except CASServiceAuthenticationFailure as err:
                raise SuspiciousOperation(err)

        # Check if proxies are allowed for this service
        for proxy in data.proxies:
            if proxy not in self.CAS_ALLOWED_PROXIES:
                raise SuspiciousOperation(f"{proxy} is not part of allowed proxies. \
                    You must add the proxy url to `CAS_ALLOWED_PROXIES` setting.")

        return data


    async def _avalidate_proxy_ticket(self, ticket) -> CASServiceValidateData:
        """Asynchronously validate a CAS proxy ticket and verify allowed proxies.

        Args:
            ticket (str): The CAS proxy ticket to validate.

        Returns:
            CASServiceValidateData: The parsed validation response.

        Raises:
            SuspiciousOperation: If validation fails or a proxy is not in
                ``CAS_ALLOWED_PROXIES``.
        """
        async with CASClient.create(
            self.CAS_ENDPOINT, self.CAS_SERVICE_URL, self.CAS_LOGIN_URL,
            http_lib = self.CAS_CLIENT_HTTPLIB, is_async = True, **self.CAS_CLIENT_KWARGS
        ) as cas:
            try:
                data = await cas.aproxy_validate(ticket, version = self.CAS_VERSION)
            except CASServiceAuthenticationFailure as err:
                raise SuspiciousOperation(err)

        for proxy in data.proxies:
            if proxy not in self.CAS_ALLOWED_PROXIES:
                raise SuspiciousOperation(f"{proxy} is not part of allowed proxies. \
                    You must add the proxy url to `CAS_ALLOWED_PROXIES` setting.")

        return data

    # ---

    def _get_user_from_cas(self, data: CASServiceValidateData) -> User:
        """Resolve a Django user from CAS validation data.

        Creates or updates the user according to ``CAS_CREATE_USER`` and
        ``CAS_UPDATE_USER``.

        Args:
            data (CASServiceValidateData): Validation data returned by CAS.

        Returns:
            Optional[User]: The resolved user instance, or ``None`` if the user
                does not exist, cannot be created, or cannot authenticate.

        Raises:
            SuspiciousOperation: If the configured ``CAS_MATCH_FIELD_ATTR`` is
                missing from the CAS response.
        """
        # Validate data returned by CAS
        if not self.validate(data):
            return None

        # Retrieving user unique identifier (usually username)
        try:
            user_id = self._get_user_id(data)
        except AttributeError:
            raise SuspiciousOperation(f"Missing {self.CAS_MATCH_FIELD_ATTR} in response from authentication backend.")

        # Retrieving UserModel instance
        user = self.get_user_by(user_id)

        # Create user if `CAS_CREATE_USER = True` and user do not exists
        created = False
        if user is None and self.CAS_CREATE_USER:
            created = True
            user = self.UserModel._default_manager.create_user(user_id)

        # If user still not exists or can't authenticate
        if user is None or not self.user_can_authenticate(user):
            return None

        # Update UserModel instance attributes
        if created or self.CAS_UPDATE_USER:
            user = self.update_user(user, data)

        return user


    async def _aget_user_from_cas(self, data: CASServiceValidateData) -> User:
        """Asynchronously resolve a Django user from CAS validation data.

        Args:
            data (CASServiceValidateData): Validation data returned by CAS.

        Returns:
            Optional[User]: The resolved user instance, or ``None`` if the user
                does not exist, cannot be created, or cannot authenticate.

        Raises:
            SuspiciousOperation: If the configured ``CAS_MATCH_FIELD_ATTR`` is
                missing from the CAS response.
        """
        if not await self.avalidate(data):
            return None

        try:
            user_id = self._get_user_id(data)
        except AttributeError:
            raise SuspiciousOperation(f"Missing {self.CAS_MATCH_FIELD_ATTR} in response from authentication backend.")
        
        user = await self.aget_user_by(user_id)

        created = False
        if user is None and self.CAS_CREATE_USER:
            created = True
            user = await self.UserModel._default_manager.acreate_user(user_id)

        if user is None or not self.user_can_authenticate(user):
            return None
        
        if created or self.CAS_UPDATE_USER:
            user = await self.aupdate_user(user, data)

        return user


    def _get_user_id(self, data: CASServiceValidateData) -> str|int:
        """Retrieve the user unique identifier from CAS validation data.

        Args:
            data (CASServiceValidateData): Validation data returned by CAS.

        Returns:
            str | int: The username or the value of ``CAS_MATCH_FIELD_ATTR``.
        """
        if self.CAS_MATCH_FIELD_ATTR is None or self.CAS_MATCH_FIELD_ATTR == "cas:user":
            return data.username
        
        return data.attrs[self.CAS_MATCH_FIELD_ATTR]


    def _set_validation_data(self, src: CASServiceValidateData, tgt: CASServiceValidateData):
        """Copy attribute values from one ``CASServiceValidateData`` to another.

        Args:
            src (CASServiceValidateData): Source validation data instance.
            tgt (CASServiceValidateData): Target validation data instance to
                populate in place.
        """
        tgt.client = src.client
        tgt.username = src.username
        tgt.proxy_granting_ticket = src.proxy_granting_ticket
        tgt.attrs = src.attrs
        tgt.proxies = src.proxies

    # ---
    
    def validate(self, data: CASServiceValidateData) -> bool:
        """Check whether CAS validation data is allowed to authenticate.

        Override this method in a subclass to filter users returned by CAS.

        Args:
            data (CASServiceValidateData): Validation data returned by CAS.

        Returns:
            bool: ``True`` if the user is allowed to authenticate, ``False``
                otherwise.
        """
        return True


    async def avalidate(self, data: CASServiceValidateData) -> bool:
        """Asynchronously check whether CAS validation data is allowed.

        Args:
            data (CASServiceValidateData): Validation data returned by CAS.

        Returns:
            bool: ``True`` if the user is allowed to authenticate, ``False``
                otherwise.
        """
        return True

    # ---

    def get_user_by(self, user_id) -> Optional[User]:
        """Return the user matching ``CAS_USERMODEL_FIELD == user_id``.

        Args:
            user_id (Any): Unique user identifier extracted from CAS data.

        Returns:
            Optional[User]: The matching user instance, or ``None`` if not
                found.
        """
        try:
            user = self.UserModel._default_manager.get(**{
                self.CAS_USERMODEL_FIELD: user_id
            })
        except self.UserModel.DoesNotExist:
            return None

        return user


    async def aget_user_by(self, user_id) -> Optional[User]:
        """Asynchronously return the user matching ``CAS_USERMODEL_FIELD``.

        Args:
            user_id (Any): Unique user identifier extracted from CAS data.

        Returns:
            Optional[User]: The matching user instance, or ``None`` if not
                found.
        """
        try:
            user = await self.UserModel._default_manager.aget(**{
                self.CAS_USERMODEL_FIELD: user_id
            })
        except self.UserModel.DoesNotExist:
            return None

        return user

    # ---

    def update_user(self, user: User, data: CASServiceValidateData) -> User:
        """Update a user by mapping CAS attributes and saving to the database.

        Args:
            user (User): The Django user instance to update.
            data (CASServiceValidateData): Validation data returned by CAS.

        Returns:
            User: The updated and saved user instance.
        """
        user = self.map_user_data(user, data)
        user.save()
        return user


    async def aupdate_user(self, user: User, data: CASServiceValidateData) -> User:
        """Asynchronously update a user by mapping CAS attributes and saving.

        Args:
            user (User): The Django user instance to update.
            data (CASServiceValidateData): Validation data returned by CAS.

        Returns:
            User: The updated and saved user instance.
        """
        user = self.map_user_data(user, data)
        await user.asave()
        return user


    def map_user_data(self, user: User, data: CASServiceValidateData) -> User:
        """Map CAS attributes onto a Django user instance.

        Must always return a user instance.

        Args:
            user (User): The Django user instance to update.
            data (CASServiceValidateData): Validation data returned by CAS.

        Returns:
            User: The user instance with mapped attributes applied.
        """
        for field, attr in self.CAS_MAP_USERDATA.items():
            if attr in data.attrs:
                setattr(user, field, data.attrs[attr])
        return user