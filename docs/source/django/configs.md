# Configuration

List of all configuration options available for PyCAS-SSO Django module :

```python
# CAS provider URL
# ---
# type: str
# required: yes
CAS_ENDPOINT = "https://cas.local/protocol/cas"

# FQDN of the login view from your application.
# This field is passed as a service argument when redirecting user to
# the CAS login page. It must be authorized by CAS provider.
# ---
# type: str
# required: yes
CAS_SERVICE_URL = "https://myapp.local/login"

# FQDN of the page where user will be redirected after logged to CAS.
# This is the page that will receive the CAS service ticket.
# ---
# type: str
CAS_LOGIN_URL = "https://myapp.local/login"

# HTTP client library used by PyCAS-SSO. If `default` is specified, it will select
# the first compatible library installed. If your Django application uses ASGI, you
# should use httpx.
# ---
# type: str
CAS_CLIENT_HTTPLIB = "default"

# HTTP client additional parameters passed during initialization.
# This is useful to set the request timeout or other option. Available options are
# specific to the HTTP client.
# ---
# type: dict[str,Any]
CAS_CLIENT_KWARGS = {}

# CAS protocol version
# Can be: 1,2 or 3. This Django integration does not support SAML/CAS.
# ---
# type: int
CAS_VERSION = 2

# Determines if the user account must be created if it does not exist 
# in the application.
# ---
# type: bool
CAS_CREATE_USER = False

# Update user model from the application after each authentication
# ---
# type: bool
CAS_UPDATE_USER = True

# User model field to use to authenticate user.
# Some applications may want to use the email field or a custom one.
# ---
# type: string
CAS_USERMODEL_FIELD = "username"

# The CAS attribute used to match the CAS_USERMODEL_FIELD in User model.
# By default is set to `cas:user` which is the username provided by CAS.
# ---
# type: str
CAS_MATCH_FIELD_ATTR = "cas:user"

# Map user CAS attributes to User instance.
# Value must be a dict[str,str] where key is the attribute from User model and
# value is the CAS attribute name.
#
# example:
#   CAS_MAP_USERDATA = { 
#       "email": "mail", 
#       "last_name": "sn", 
#       "first_name": "givenName" 
#   }
#
# For more advanced mapping, check the FAQ >> Advanced mapping.
# ---
# type: dict[str,str]
CAS_MAP_USERDATA = {}

# Query parameter where the page to redirect the user after log in is stored
# ---
# type: str
CAS_REDIRECT_FIELD = "next"

# Error message if authentication fails due to non-existing or unallowed user account.
# ---
# type: str
CAS_ERROR_MSG = "Your account does not exist or is not authorized to log in."

# Only allow HTTPS for redirect URL. This does not apply to internal URL.
# ---
# type: bool
CAS_REDIRECT_HTTPS_ONLY = False

# Default page URL to redirect user after log in.
# ---
# type: str
CAS_LOGIN_REDIRECT_URL = LOGIN_REDIRECT_URL

# Default page URL to redirect user after log out.
# ---
# type: str
CAS_LOGOUT_REDIRECT_URL = LOGOUT_REDIRECT_URL

# URI for log in error view
# ---
# type: str
CAS_ERROR_REDIRECT_URL = "/login/error"

# FQDN of the page CAS provider will send the proxy granting ticket to the
# application after user log in. If the value is set to None, PGT will not be
# asked to CAS provider.
# ---
# type: str
CAS_PROXY_CALLBACK_URL = "https://myapp.local/login/proxy/callback"

# Set either or not table for storing user PGT must be created and managed by
# Django's migration. If you are not using CAS proxy there is not need to
# create this table.
# ---
# type: bool
CAS_PROXY_CREATE_TABLE = False

# Name of the table used to store user PGT.
# ---
# type: str
CAS_PROXY_TABLE_NAME = "auth_cas_user_proxy"

# Session attribute name used to store entry id corresponding to the connected 
# user PGT in user PGT table.
# ---
# type: str
CAS_PROXY_SESSION_FIELD = "_cas_user_proxy"

# Header attribute name that contain proxy ticket used by `CASProxyMiddleware`
# to authenticate user.
# ---
# type: str
CAS_PROXY_TICKET_HEADER = "X-CAS-Ticket"

# List of allowed services to use proxy ticket for user authentication.
# ---
# type: list[str]
CAS_ALLOWED_PROXIES = []
```