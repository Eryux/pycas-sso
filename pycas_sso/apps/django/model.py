# SPDX-License-Identifier: BSD-3-Clause

from django.db import models
from django.http import HttpRequest
from django.contrib.auth.models import User

from pycas_sso.cas import CASClient

from .config import get_from_settings


class CASUserProxyManager(models.Manager):

    def get_proxy_ticket(self, request: HttpRequest, service: str) -> str:
        """
            Retrieve CASUserProxy for connected user and generate a proxy
            ticket for specified service.
        """
        user_proxy = self.get(
            pk = request.session.get(get_from_settings("CAS_PROXY_SESSION_FIELD")),
            user = request.user
        )
        return user_proxy.get_proxy_ticket_for(service)


    async def aget_proxy_ticket(self, request: HttpRequest, service: str) -> str:
        """
            Same as `get_proxy_ticket` but in an async context.
        """
        user_proxy = await self.aget(
            pk = await request.session.aget(get_from_settings("CAS_PROXY_SESSION_FIELD")),
            user = await request.auser()
        )
        return await user_proxy.aget_proxy_ticket_for(service)
    

    def save_proxy_granting_ticket(self, user: User, pgt_iou: str, save: bool = True) -> 'CASUserProxy':
        """
            Save pgtiou in database and return CASUserProxy instance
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
        """
            Same as `save_proxy_granting_ticket` but in an async context.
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

    objects = CASUserProxyManager()

    class Meta:
        managed = get_from_settings("CAS_PROXY_CREATE_TABLE")

        db_table = get_from_settings("CAS_PROXY_TABLE_NAME")
        

    user = models.ForeignKey(User, on_delete = models.CASCADE, null = True)

    pgt_iou = models.CharField(max_length = 254)

    pgt_id = models.CharField(max_length = 254, null = True)

    creation_date = models.DateTimeField(auto_now = True)


    def get_proxy_ticket_for(self, target_service: str) -> str:
        """
            Retrieve a proxy ticket for `target_service` from CAS provider.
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
        """
            Same as `get_proxy_ticket_for` but in an async context.
        """
        if self.pgt_id is None:
            raise ValueError("`pgt_id` must be filled.")

        async with CASClient.create(
            get_from_settings("CAS_ENDPOINT"),
            get_from_settings("CAS_SERVICE_URL"), 
            get_from_settings("CAS_LOGIN_URL"),
            http_lib = get_from_settings("CAS_CLIENT_HTTPLIB"),
            **(get_from_settings("CAS_CLIENT_KWARGS"))
        ) as cas:
            data = await cas.aproxy(self.pgt_id, target_service)

        return data.proxy_ticket