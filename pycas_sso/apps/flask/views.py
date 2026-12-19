# SPDX-License-Identifier: BSD-3-Clause

from flask import Blueprint
from flask import request, session
from flask import redirect, flash, url_for

from werkzeug.exceptions import BadRequest, HTTPException

from pycas_sso.cas import CASClient

from .config import get_setting
from .utils import get_backend
from .exceptions import CASAuthenticationException

# ---

bp = Blueprint("auth:cas", __name__, url_prefix = "/auth/cas")

# ---

def get_redirect_url(request):
    """Determine the post-login redirect URL for the current Flask request.

    Args:
        request (Request): The incoming Flask request object.

    Returns:
        str: The redirect URL from query args, session, or
            ``CAS_LOGIN_REDIRECT_URL``.
    """
    url = request.args.get(
        get_setting("CAS_REDIRECT_FIELD"), session.get("_login_next", None)
    )

    if url:
        return url
    return url_for(get_setting("CAS_LOGIN_REDIRECT_URL"))

# ---

@bp.route("/login", methods = ["GET"])
def login():
    """Validate a CAS service ticket or redirect to the CAS login form.

    Returns:
        Response: Redirect to the next URL, error URL, or CAS login form.

    Raises:
        HTTPException: If ticket validation raises
            ``CASAuthenticationException``.
    """
    if ticket := request.args.get("ticket", None):
        # Verify the service ticket
        try:
            user = get_backend().authenticate(ticket = ticket)
        except CASAuthenticationException as err:
            raise HTTPException(err)

        if user:
            # Verify user data by calling method in CAS_VALIDATE_FUNC.
            # This allow application to filter users.
            is_valid_user = True
            for func in get_setting("CAS_VALIDATE_FUNC"):
                if not func(user):
                    is_valid_user = False
                    break

            if is_valid_user:
                # Call login callback in CAS_LOGIN_CALLBACK.
                # This allow application to login the user.
                login_func = get_setting("CAS_LOGIN_CALLBACK")
                if login_func is not None:
                    login_func(user)

                # Redirect to the next url or CAS_LOGIN_REDIRECT_URL
                return redirect(get_redirect_url(request))

        flash(get_setting("CAS_ERROR_MSG"), "error")
        return redirect(
            url_for(get_setting("CAS_ERROR_REDIRECT_URL"))
        )

    # No service ticket, user may not be connected. Redirect to CAS login form:
    next_url = request.args.get(get_setting("CAS_REDIRECT_FIELD"), None)
    if next_url:
        session["_login_next"] = next_url

    with CASClient.create(
        get_setting("CAS_ENDPOINT"), get_setting("CAS_SERVICE_URL"), get_setting("CAS_LOGIN_URL"),
        http_lib = get_setting("CAS_CLIENT_HTTPLIB"), **get_setting("CAS_CLIENT_KWARGS")
    ) as cas:
        if next_url:
            login_url = cas.login_form_url(extra_params = {
                get_setting("CAS_REDIRECT_FIELD"): next_url
            })
        else:
            login_url = cas.login_form_url()

        return redirect(login_url)

# ---

@bp.route("/logout", methods = ["GET"])
def logout():
    """Log out the user from the application and redirect to CAS logout.

    Calls ``CAS_LOGOUT_CALLBACK`` if configured before redirecting.

    Returns:
        Response: Redirect to the CAS server logout URL.
    """
    # Call login callback in CAS_LOGOUT_CALLBACK.
    # This allow application to logout the user.
    logout_func = get_setting("CAS_LOGOUT_CALLBACK")
    if logout_func is not None:
        logout_func()

    # Redirect the user to CAS logout page
    with CASClient.create(
        get_setting("CAS_ENDPOINT"), get_setting("CAS_SERVICE_URL"), get_setting("CAS_LOGIN_URL"),
        http_lib = get_setting("CAS_CLIENT_HTTPLIB"), **get_setting("CAS_CLIENT_KWARGS")
    ) as cas:
        return redirect(
            cas.logout_url(service = get_setting("CAS_LOGOUT_REDIRECT_URL"))
        )

# ---

@bp.route("/proxy/callback", methods = ["GET"])
def proxy_callback():
    """Handle CAS proxy callback requests by forwarding ``pgtIou`` and ``pgtId``.

    Invokes the configured ``CAS_PROXY_CALLBACK`` function when both
    parameters are present.

    Returns:
        tuple[str, int]: Empty response body with HTTP status code 200.

    Raises:
        BadRequest: If ``pgtIou`` or ``pgtId`` query parameter is missing.
    """
    pgt_iou = request.args.get("pgtIou", None)
    if not pgt_iou:
        raise BadRequest("Parameter `pgtIou` is missing.")

    pgt_id = request.args.get("pgtId", None)
    if not pgt_id:
        raise BadRequest("Parameter `pgtId` is missing.")

    # Call login callback in CAS_PROXY_CALLBACK.
    # This allow application to store pgtIou and pgtId for later use.
    callback_func = get_setting("CAS_PROXY_CALLBACK")
    if callback_func is not None:
        callback_func(pgt_iou, pgt_id)

    return "", 200