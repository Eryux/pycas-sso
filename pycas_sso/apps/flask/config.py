# SPDX-License-Identifier: BSD-3-Clause

from flask import current_app


CAS_DEFAULT_SETTINGS = {
    "CAS_CLIENT_HTTPLIB": "default",
    "CAS_CLIENT_KWARGS": {},
    "CAS_VERSION": 2,
    "CAS_VALIDATE_FUNC": [],
    "CAS_LOGIN_CALLBACK": None,
    "CAS_LOGOUT_CALLBACK": None,
    "CAS_PROXY_CALLBACK": None,
    "CAS_REDIRECT_FIELD": "next",
    "CAS_ERROR_MSG": "Your account does not exist or is not authorized to log in.",
    "CAS_LOGIN_REDIRECT_URL": "/",
    "CAS_LOGOUT_REDIRECT_URL": "/",
    "CAS_ERROR_REDIRECT_URL": "/",
    "CAS_ALLOWED_PROXIES": [],
    "CAS_PROXY_CALLBACK_URL": None,
    "CAS_PROXY_TICKET_HEADER": "X-CAS-Ticket",
}


def get_setting(option: str):
    return current_app.config[option]