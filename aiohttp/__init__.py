'''A lightweight stub of the aiohttp package for environments where the real library cannot be compiled.

Only the subset used by ``modules.prober`` is implemented:
  * ``ClientSession`` with async ``get`` returning a ``Response`` object
  * ``TCPConnector`` (ignored – present for compatibility)
  * Exceptions ``ClientResponseError``, ``ClientConnectorError``, ``ServerTimeoutError``

The implementation delegates the actual request to ``requests`` and runs it
in a thread via ``asyncio.to_thread`` so the calling code can remain fully
asynchronous.
'''

import asyncio
import requests
from typing import List

# Exceptions matching aiohttp's public API
class ClientResponseError(Exception):
    pass

class ClientConnectorError(Exception):
    pass

class ServerTimeoutError(Exception):
    pass


class TCPConnector:
    """Compatibility stub – the real aiohttp TCPConnector accepts many
    arguments; here we only need the ``ssl`` flag used in ``prober``.
    """

    def __init__(self, *, ssl: bool = True):
        self.ssl = ssl


class _ResponseWrapper:
    """Wrap a ``requests.Response`` to expose the attributes accessed by the
    probe module.
    """

    def __init__(self, response: requests.Response):
        self._resp = response
        self.status = response.status_code
        self.headers = response.headers
        self.history = response.history  # list of ``requests.Response`` objects
        self.url = str(response.url)

    async def text(self) -> str:
        # ``requests`` already reads the content synchronously; we off‑load it to a thread.
        return await asyncio.to_thread(lambda: self._resp.text)


class ClientSession:
    """Very small async‑compatible wrapper around ``requests``.

    It implements ``__aenter__``/``__aexit__`` so it can be used with ``async
    with`` just like the real ``aiohttp.ClientSession``.
    """

    def __init__(self, *, connector: TCPConnector = None):
        self._connector = connector

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        # No persistent resources to close.
        return False

    async def get(self, url: str, *, timeout: int = None, allow_redirects: bool = True):
        """Perform an HTTP GET request in a background thread.

        Parameters are compatible with the subset used in ``prober.py``.
        """
        try:
            # ``requests`` verifies SSL by default; the caller may have disabled it via the connector.
            verify = True if (self._connector is None or self._connector.ssl) else False
            response = await asyncio.to_thread(
                requests.get,
                url,
                timeout=timeout,
                allow_redirects=allow_redirects,
                verify=verify,
            )
            return _ResponseWrapper(response)
        except requests.exceptions.Timeout as exc:
            raise ServerTimeoutError(str(exc))
        except requests.exceptions.RequestException as exc:
            raise ClientConnectorError(str(exc))

# Export symbols that the real aiohttp provides and the probe module imports.
__all__ = [
    "ClientSession",
    "TCPConnector",
    "ClientResponseError",
    "ClientConnectorError",
    "ServerTimeoutError",
]
