'''Passive subdomain enumeration using crt.sh and HackerTarget APIs.'''
import requests
import time
import logging
from typing import List

# Configure basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CRTSH_URL = "https://crt.sh/?q=%25.{}&output=json"
HACKERTARGET_URL = "https://api.hackertarget.com/hostsearch/?q={}"

def _request_with_backoff(url: str, params: dict = None, max_retries: int = 3, backoff_factor: float = 1.5) -> requests.Response:
    """Perform GET request with exponential backoff.

    Args:
        url: Target URL.
        params: Query parameters.
        max_retries: Number of attempts.
        backoff_factor: Multiplier for sleep time.
    Returns:
        requests.Response object.
    """
    attempt = 0
    while attempt < max_retries:
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response
        except requests.RequestException as e:
            attempt += 1
            wait = backoff_factor ** attempt
            logger.warning(f"Request to {url} failed (attempt {attempt}/{max_retries}): {e}. Retrying in {wait:.1f}s")
            time.sleep(wait)
    raise RuntimeError(f"Failed to fetch data from {url} after {max_retries} attempts")

def _parse_crtsh(data: List[dict]) -> List[str]:
    subdomains = set()
    for entry in data:
        name_value = entry.get('name_value')
        if not name_value:
            continue
        # crt.sh may return multiple names separated by newline
        for line in name_value.split('\n'):
            line = line.strip()
            if line.startswith('*.'):
                line = line[2:]
            subdomains.add(line.lower())
    return list(subdomains)

def _parse_hackertarget(text: str) -> List[str]:
    subdomains = set()
    for line in text.splitlines():
        parts = line.split(',')
        if len(parts) >= 1:
            subdomains.add(parts[0].strip().lower())
    return list(subdomains)

def enumerate_subdomains(domain: str) -> List[str]:
    """Return a list of unique subdomains discovered passively.

    The function queries crt.sh and HackerTarget, deduplicates results and
    normalises them to lower‑case strings.
    """
    logger.info(f"Starting passive enumeration for {domain}")
    # crt.sh query
    crt_url = CRTSH_URL.format(domain)
    try:
        resp = _request_with_backoff(crt_url)
        crt_data = resp.json()
        crt_subs = _parse_crtsh(crt_data)
    except Exception as exc:
        logger.error(f"crt.sh query failed: {exc}")
        crt_subs = []

    # HackerTarget query
    try:
        resp = _request_with_backoff(HACKERTARGET_URL.format(domain))
        ht_subs = _parse_hackertarget(resp.text)
    except Exception as exc:
        logger.error(f"HackerTarget query failed: {exc}")
        ht_subs = []

    # Combine and deduplicate
    all_subs = set(crt_subs) | set(ht_subs)
    logger.info(f"Passive enumeration found {len(all_subs)} unique subdomains")
    return list(all_subs)
