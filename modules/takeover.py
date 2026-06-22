'''Subdomain takeover detection module.'''
import logging
from typing import List, Set

import dns.resolver

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Fingerprint list of services known to be vulnerable to takeover.
# Each entry is a tuple (service_name, identifying_substring)
TAKEOVER_FINGERPRINTS = [
    ("AWS S3", "s3-website"),
    ("GitHub Pages", "github.io"),
    ("Heroku", "herokudns"),
    ("Fastly", "fastly.net"),
    ("Shopify", "myshopify.com"),
    ("Pantheon", "pantheonsite.io"),
    ("Tumblr", "tumblr.com"),
    ("Ghost", "ghost.io"),
    ("Surge.sh", "surge.sh"),
    ("Netlify", "netlify.com"),
]

# Known error strings returned by services when a resource does not exist.
ERROR_STRINGS = [
    "NoSuchBucket",
    "There is no such app",
    "The requested URL was not found on this server",
    "We could not find what you're looking for",
]

def _resolve_cname(host: str) -> List[str]:
    """Return a list of CNAME target strings for a given host.

    If the host has no CNAME record, return an empty list.
    """
    try:
        answers = dns.resolver.resolve(host, "CNAME")
        return [rdata.target.to_text().rstrip('.') for rdata in answers]
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN, dns.resolver.NoNameservers):
        return []
    except Exception as e:
        logger.debug(f"CNAME lookup error for {host}: {e}")
        return []

def _fetch_http_error(host: str) -> str:
    """Perform a simple HTTP GET to retrieve response body for error string detection.
    This function is lightweight and used only for takeover candidates.
    """
    import urllib.request
    try:
        with urllib.request.urlopen(f"http://{host}", timeout=5) as resp:
            return resp.read().decode(errors="ignore")
    except Exception:
        return ""

def check_takeovers(subdomains: List[str]) -> List[str]:
    """Identify subdomains that may be vulnerable to takeover.

    The function checks CNAME targets against a fingerprint list and also
    inspects HTTP responses for known error messages.

    Returns a list of subdomain strings considered at‑risk.
    """
    at_risk: Set[str] = set()
    for sub in subdomains:
        cname_targets = _resolve_cname(sub)
        for target in cname_targets:
            lowered = target.lower()
            for service, fingerprint in TAKEOVER_FINGERPRINTS:
                if fingerprint in lowered:
                    at_risk.add(sub)
                    logger.info(f"{sub} matches fingerprint for {service} (CNAME: {target})")
        # If no CNAME but HTTP returns a known error, also flag
        if not cname_targets:
            body = _fetch_http_error(sub)
            if any(err.lower() in body.lower() for err in ERROR_STRINGS):
                at_risk.add(sub)
                logger.info(f"{sub} returned known takeover error string on HTTP request")
    return list(at_risk)
