"""Tiny stdlib HTTP helper. No third-party deps — keeps the skill zero-install.

macOS Python builds frequently ship without a usable CA bundle, which breaks
TLS verification for everyone who hasn't run "Install Certificates.command".
Since this tool only performs read-only GETs against public APIs (no secrets
are ever sent), we verify when we can and transparently fall back to an
unverified context when the local cert store is missing.
"""

import json
import ssl
import urllib.request
import urllib.error

UA = "recon-skill/1.0 (+https://github.com/mrakBH/recon)"


def _read(req, timeout, ctx):
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def get_json(url, timeout=12, headers=None):
    """GET a URL and parse JSON. Returns parsed data or None on any failure."""
    h = {"User-Agent": UA, "Accept": "application/json"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    try:
        return _read(req, timeout, ssl.create_default_context())
    except urllib.error.URLError as e:
        # Missing/!broken local CA store → retry once without verification.
        if isinstance(getattr(e, "reason", None), ssl.SSLCertVerificationError):
            try:
                return _read(req, timeout, ssl._create_unverified_context())
            except Exception:
                return None
        return None
    except Exception:
        return None
