# Configuration

List of all configuration options available for PyCAS-SSO with Flask :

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
CAS_SERVICE_URL = "https://myapp.local/auth/cas/login"

# FQDN of the page where user will be redirected after logged to CAS.
# This is the page that will receive the CAS service ticket.
# ---
# type: str
CAS_LOGIN_URL = "https://myapp.local/auth/cas/login"

# HTTP client library used by PyCAS-SSO. If `default` is specified, it will select
# the first compatible library installed otherwise choose between requests or httpx.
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
# Can be: 1,2 or 3. This integration does not support SAML/CAS.
# ---
# type: int
CAS_VERSION = 2

# Python functions called to validate CAS user before login.
# ---
# type: Callable
CAS_VALIDATE_FUNC = []

# Python method to authenticate CAS user on the application.
# ---
# type: Callable
CAS_LOGIN_CALLBACK = None

# Python method to logout user from the application before logout
# from CAS.
# ---
# type: Callable
CAS_LOGOUT_CALLBACK = None

# Python method to store Proxy Granting Ticket from CAS callback
# after user login.
# ---
# type: Callable
CAS_PROXY_CALLBACK = None

# Query parameter where the page to redirect the user after log in is stored
# ---
# type: str
CAS_REDIRECT_FIELD = "next"

# Error message if CAS user validation fail.
# ---
# type: str
CAS_ERROR_MSG = "Your account does not exist or is not authorized to log in."

# Default route to redirect user after log in.
# ---
# type: str
CAS_LOGIN_REDIRECT_URL = ""

# Default page URL to redirect user after log out.
# ---
# type: str
CAS_LOGOUT_REDIRECT_URL = "https://myapp.local/"

# Route for login error view
# ---
# type: str
CAS_ERROR_REDIRECT_URL = ""

# List of allowed services to use proxy ticket for user authentication.
# ---
# type: list[str]
CAS_ALLOWED_PROXIES = []

# FQDN of the page CAS provider will send the proxy granting ticket to the
# application after user log in. If the value is set to None, PGT will not be
# asked to CAS provider.
# ---
# type: str
CAS_PROXY_CALLBACK_URL = "https://myapp.local/auth/cas/proxy/callback"

# Header attribute name that contain proxy ticket used by `proxy_ticket_required`
# to authenticate user.
# ---
# type: str
CAS_PROXY_TICKET_HEADER = "X-CAS-Ticket"
```