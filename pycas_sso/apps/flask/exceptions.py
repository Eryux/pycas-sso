# SPDX-License-Identifier: BSD-3-Clause

from werkzeug.exceptions import HTTPException


class CASAuthenticationException(HTTPException):
    """HTTP exception raised when CAS authentication fails in Flask."""

    code = 500
    description = 'An error occured during CAS authentication.'