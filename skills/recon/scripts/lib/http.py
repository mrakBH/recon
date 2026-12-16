"""Fetch public JSON using system trust. Never forward credentials to redirects."""
import json
import os
import sys
import ssl
import urllib.request
import urllib.error
from urllib.parse import urlsplit

UA = "recon-skill/1.1 (+https://github.com/mrakBH/recon)"


class SourceError(Exception):
    """Short, displayable failure without request details."""


class DirectOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise SourceError("redirect")


def get_json(url, timeout=12, headers=None):
    target = urlsplit(url)
    if target.scheme != "https" or not target.hostname:
        raise SourceError("invalid destination")
    h = {"User-Agent": UA, "Accept": "application/json", **(headers or {})}
    if any(k.lower() == "authorization" for k in h) and target.netloc != "api.github.com":
        raise SourceError("invalid credential destination")
    req = urllib.request.Request(url, headers=h)
    context = ssl.create_default_context()
    if (sys.platform == "darwin" and not context.get_ca_certs()
            and "SSL_CERT_FILE" not in os.environ and "SSL_CERT_DIR" not in os.environ
            and os.path.isfile("/etc/ssl/cert.pem")):
        context.load_verify_locations(cafile="/etc/ssl/cert.pem")
    opener = urllib.request.build_opener(
        DirectOnly(), urllib.request.HTTPSHandler(context=context)
    )
    try:
        with opener.open(req, timeout=timeout) as response:
            data = json.loads(response.read())
        if not isinstance(data, dict):
            raise SourceError("unexpected response")
        return data
    except urllib.error.HTTPError as error:
        raise SourceError(f"HTTP {error.code}") from None
    except (OSError, ValueError):
        raise SourceError("connection, TLS or JSON error") from None
