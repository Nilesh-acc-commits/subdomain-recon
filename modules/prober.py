'''Asynchronous HTTP probing of subdomains using aiohttp.'''
import asyncio
import logging
from typing import List, Dict

import aiohttp
from aiohttp import ClientResponseError, ClientConnectorError, ServerTimeoutError
from config import HTTP_TIMEOUT, MAX_CONCURRENT_HTTP

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

async def _fetch(session: aiohttp.ClientSession, url: str) -> Dict:
    """Fetch a URL and return probe details.

    Returns a dict with keys: url, status, title, server, content_length, redirects.
    """
    result = {
        "url": url,
        "status": None,
        "title": None,
        "server": None,
        "content_length": None,
        "redirects": []
    }
    try:
        resp = await session.get(url, timeout=HTTP_TIMEOUT, allow_redirects=True)
        result["status"] = resp.status
        result["server"] = resp.headers.get("Server")
        result["content_length"] = resp.headers.get("Content-Length")
        # Follow redirect chain
        history = resp.history
        result["redirects"] = [str(r.url) for r in history]
        # Attempt to extract title
        try:
            text = await resp.text()
            start = text.find('<title>')
            end = text.find('</title>', start)
            if start != -1 and end != -1:
                title = text[start + 7:end].strip()
                result["title"] = title
        except Exception:
            result["title"] = None
    except (ClientResponseError, ClientConnectorError, ServerTimeoutError, asyncio.TimeoutError) as e:
        logger.debug(f"Request to {url} failed: {e}")
    except Exception as e:
        logger.warning(f"Unexpected error fetching {url}: {e}")
    return result

async def _probe_host(host: str, semaphore: asyncio.Semaphore, session: aiohttp.ClientSession) -> Dict:
    async with semaphore:
        # Try HTTPS first, then HTTP if HTTPS fails
        for scheme in ["https", "http"]:
            url = f"{scheme}://{host}"
            result = await _fetch(session, url)
            if result["status"] is not None:
                return result
        # If both fail, return minimal info
        return {"url": host, "status": None, "title": None, "server": None, "content_length": None, "redirects": []}

async def probe_subdomains(subdomains: List[str]) -> List[Dict]:
    """Probe a list of subdomains concurrently.

    Returns a list of dictionaries with probe information for each subdomain.
    """
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_HTTP)
    connector = aiohttp.TCPConnector(ssl=False)  # ignore SSL verification for speed
    async with aiohttp.ClientSession(connector=connector) as session:
        tasks = [_probe_host(sub, semaphore, session) for sub in subdomains]
        results = await asyncio.gather(*tasks)
    return results
