# SPDX-License-Identifier: BSD-3-Clause

from django.db import models
from django.http import HttpRequest
from django.contrib.auth.models import User

from pycas_sso.cas import CASClient

from .config import get_from_settings


class CASUserProxyManager(models.Manager):
    """Custom manager for ``CASUserProxy`` providing ticket helper methods."""

    def get_proxy_ticket(self, request: HttpRequest, service: str) -> str:
        """Retrieve the user's proxy entry and request a proxy ticket.

        Args:
            request (HttpRequest): The incoming Django HTTP request containing
                the authenticated user and session.
            service (str): Target service URL for which to request a proxy
                ticket.

        Returns:
            str: The CAS proxy ticket issued for ``service``.
        """
        user_proxy = self.get(
            pk = request.session.get(get_from_settings("CAS_PROXY_SESSION_FIELD")),
            user = request.user
        )
        return user_proxy.get_proxy_ticket_for(service)


    async def aget_proxy_ticket(self, request: HttpRequest, service: str) -> str:
        """Asynchronously retrieve the user's proxy entry and request a proxy ticket.

        Args:
            request (HttpRequest): The incoming Django HTTP request containing
                the authenticated user and session.
            service (str): Target service URL for which to request a proxy
                ticket.

        Returns:
            str: The CAS proxy ticket issued for ``service``.
        """
        user_proxy = await self.aget(
            pk = await request.session.aget(get_from_settings("CAS_PROXY_SESSION_FIELD")),
            user = await request.auser()
        )
        return await user_proxy.aget_proxy_ticket_for(service)
    

    def save_proxy_granting_ticket(self, user: User, pgt_iou: str, save: bool = True) -> 'CASUserProxy':
        """Associate a PGTIOU with a user and optionally persist the record.

        Args:
            user (User): The authenticated Django user.
            pgt_iou (str): The proxy-granting ticket IOU returned by CAS.
            save (bool, optional): Whether to save the instance to the
                database. Defaults to True.

        Returns:
            CASUserProxy: The updated or newly created ``CASUserProxy``
                instance.
        """
        try:
            user_proxy = CASUserProxy.objects.get(pgt_iou = pgt_iou)
        except CASUserProxy.DoesNotExist:
            user_proxy = CASUserProxy(pgt_iou = pgt_iou)

        user_proxy.user = user

        if save:
            user_proxy.save()

        return user_proxy


    async def asave_proxy_granting_ticket(self, user: User, pgt_iou: str, save: bool = True) -> 'CASUserProxy':
        """Asynchronously associate a PGTIOU with a user and optionally persist it.

        Args:
            user (User): The authenticated Django user.
            pgt_iou (str): The proxy-granting ticket IOU returned by CAS.
            save (bool, optional): Whether to save the instance to the
                database. Defaults to True.

        Returns:
            CASUserProxy: The updated or newly created ``CASUserProxy``
                instance.
        """
        try:
            user_proxy = await CASUserProxy.objects.aget(pgt_iou = pgt_iou)
        except CASUserProxy.DoesNotExist:
            user_proxy = CASUserProxy(pgt_iou = pgt_iou)

        user_proxy.user = user

        if save:
            await user_proxy.asave()

        return user_proxy



class CASUserProxy(models.Model):
    """Model storing CAS proxy-granting ticket mappings for users."""

    objects = CASUserProxyManager()

    class Meta:
        """Django model metadata configured from CAS settings."""

        managed = get_from_settings("CAS_PROXY_CREATE_TABLE")

        db_table = get_from_settings("CAS_PROXY_TABLE_NAME")
        

    user = models.ForeignKey(User, on_delete = models.CASCADE, null = True)

    pgt_iou = models.CharField(max_length = 254)

    pgt_id = models.CharField(max_length = 254, null = True)

    creation_date = models.DateTimeField(auto_now = True)


    def get_proxy_ticket_for(self, target_service: str) -> str:
        """Retrieve a proxy ticket for ``target_service`` from the CAS server.

        Args:
            target_service (str): Target service URL for the proxy ticket.

        Returns:
            str: The issued proxy ticket.

        Raises:
            ValueError: If ``pgt_id`` is ``None``.
        """
        if self.pgt_id is None:
            raise ValueError("`pgt_id` must be filled.")

        with CASClient.create(
            get_from_settings("CAS_ENDPOINT"),
            get_from_settings("CAS_SERVICE_URL"), 
            get_from_settings("CAS_LOGIN_URL"),
            http_lib = get_from_settings("CAS_CLIENT_HTTPLIB"),
            **(get_from_settings("CAS_CLIENT_KWARGS"))
        ) as cas:
            data = cas.proxy(self.pgt_id, target_service)

        return data.proxy_ticket


    async def aget_proxy_ticket_for(self, target_service: str) -> str:
        """Asynchronously retrieve a proxy ticket for ``target_service``.

        Args:
            target_service (str): Target service URL for the proxy ticket.

        Returns:
            str: The issued proxy ticket.

        Raises:
            ValueError: If ``pgt_id`` is ``None``.
        """
        if self.pgt_id is None:
            raise ValueError("`pgt_id` must be filled.")

        async with CASClient.create(
            get_from_settings("CAS_ENDPOINT"),
            get_from_settings("CAS_SERVICE_URL"), 
            get_from_settings("CAS_LOGIN_URL"),
            http_lib = get_from_settings("CAS_CLIENT_HTTPLIB"),
            is_async = True,
            **(get_from_settings("CAS_CLIENT_KWARGS"))
        ) as cas:
            data = await cas.aproxy(self.pgt_id, target_service)

        return data.proxy_ticket