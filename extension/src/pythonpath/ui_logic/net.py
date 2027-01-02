import json
import os
import socket
import ssl
import urllib.error
import urllib.request
from typing import Optional

CACERT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cacert.pem")


class ConnectionFailed(Exception):
    """A network failure, described in words the user can act on."""


def create_bundled_context() -> ssl.SSLContext:
    """Trust the system's root certificates plus the ones we bundle.

    LibreOffice's Python only sees roots already installed on the system. That
    list can be incomplete (Windows downloads roots on demand, which Python
    doesn't trigger), so a valid certificate may otherwise be rejected.
    """
    context = ssl.create_default_context()
    try:
        # Passed as data, not as a path, so OpenSSL never has to open a file
        # from a profile folder with non-ASCII characters in its name.
        with open(CACERT_PATH, encoding="ascii") as f:
            context.load_verify_locations(cadata=f.read())
    except (OSError, ValueError):
        # Unreadable bundle: the system's own roots may still be enough.
        pass
    return context


def fetch_json(
    req: urllib.request.Request,
    timeout: Optional[float] = None,
    use_bundled_roots: bool = False,
):
    """Send the request and return (parsed JSON body, response headers).

    A timeout of None waits forever. use_bundled_roots is meant for our own API
    only: for servers the user picked, the system alone decides what to trust.

    HTTP error statuses are raised as urllib.error.HTTPError, for the caller to
    handle; failures to connect are raised as ConnectionFailed.
    """
    context = create_bundled_context() if use_bundled_roots else None
    host = req.host  # urllib overwrites req.host when a proxy is in use
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=context) as response:
            return json.loads(response.read().decode("utf-8")), response.headers
    except urllib.error.HTTPError:
        raise
    except OSError as e:  # includes URLError, timeouts and dropped connections
        raise ConnectionFailed(describe_error(e, host)) from e


def describe_error(error: OSError, host: str) -> str:
    reason = getattr(error, "reason", error)

    if isinstance(reason, ssl.SSLCertVerificationError):
        message = (
            f"Could not connect securely to {host} because its certificate isn't "
            "trusted by this computer.\nCheck that your system's date and time are "
            "correct. If your network, proxy or antivirus inspects secure "
            "connections, ask your IT administrator for help."
        )
    elif isinstance(reason, socket.timeout):
        message = f"{host} took too long to respond. Please try again."
    elif isinstance(reason, socket.gaierror):
        message = (
            f"Could not find {host}. Check your internet connection and try again."
        )
    else:
        message = (
            f"Could not connect to {host}. Check your connection, and any firewall "
            "or proxy settings, then try again."
        )

    return f"{message}\n\nDetails: {reason}"
