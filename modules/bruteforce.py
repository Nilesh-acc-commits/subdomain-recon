'''Brute‑force DNS subdomain discovery using async resolution.'''
import asyncio
import random
import logging
from pathlib import Path
from typing import List, Tuple, Set

import dns.asyncresolver
import dns.exception

from config import DNS_TIMEOUT, MAX_CONCURRENT_DNS, RETRY_ATTEMPTS

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

async def _resolve(subdomain: str, resolver: dns.asyncresolver.Resolver) -> Tuple[str, Set[str]]:
    """Resolve a subdomain to its A records.

    Returns a tuple of the subdomain and a set of IP strings. If resolution fails,
    the set will be empty.
    """
    try:
        answer = await resolver.resolve(subdomain, "A", lifetime=DNS_TIMEOUT)
        return subdomain, {rdata.address for rdata in answer}
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, dns.exception.Timeout):
        return subdomain, set()
    except Exception as e:
        logger.warning(f"Unexpected error resolving {subdomain}: {e}")
        return subdomain, set()

async def _detect_wildcard(resolver: dns.asyncresolver.Resolver) -> Set[str]:
    """Detect wildcard DNS by resolving a random subdomain unlikely to exist.

    Returns the set of IPs returned for the random query. If empty, no wildcard.
    """
    test_sub = f"nonexistent-{random.randint(1_000_000, 9_999_999)}.{resolver.nameservers[0]}"
    _, ips = await _resolve(test_sub, resolver)
    return ips

async def _brute_worker(queue: asyncio.Queue, semaphore: asyncio.Semaphore, resolver: dns.asyncresolver.Resolver, results: List[Tuple[str, Set[str]]]):
    while True:
        sub = await queue.get()
        async with semaphore:
            for attempt in range(RETRY_ATTEMPTS):
                subdomain, ips = await _resolve(sub, resolver)
                if ips:
                    results.append((subdomain, ips))
                    break
                # If no result, retry after short backoff
                await asyncio.sleep(0.5 * (attempt + 1))
        queue.task_done()

async def brute_force(domain: str, wordlist_path: str) -> List[Tuple[str, Set[str]]]:
    """Load a wordlist and perform asynchronous DNS brute‑forcing.

    Args:
        domain: Target base domain (e.g., ``example.com``).
        wordlist_path: Path to a file containing sub‑domain prefixes, one per line.

    Returns:
        A list of tuples ``(subdomain, set_of_ips)`` for each subdomain that
        resolved to at least one IP address.
    """
    resolver = dns.asyncresolver.Resolver()
    resolver.lifetime = DNS_TIMEOUT

    # Detect wildcard IPs to filter out later
    wildcard_ips = await _detect_wildcard(resolver)
    logger.info(f"Wildcard detection yielded {len(wildcard_ips)} IPs (if any).")

    queue = asyncio.Queue()
    results: List[Tuple[str, Set[str]]] = []
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_DNS)

    # Load wordlist and enqueue full hostnames
    wordlist_file = Path(wordlist_path)
    if not wordlist_file.is_file():
        raise FileNotFoundError(f"Wordlist not found: {wordlist_path}")
    with wordlist_file.open("r", encoding="utf-8") as f:
        for line in f:
            prefix = line.strip()
            if not prefix or prefix.startswith('#'):
                continue
            full = f"{prefix}.{domain}".lower()
            await queue.put(full)

    # Spawn workers
    workers = []
    for _ in range(MAX_CONCURRENT_DNS):
        workers.append(asyncio.create_task(_brute_worker(queue, semaphore, resolver, results)))

    await queue.join()
    for w in workers:
        w.cancel()
    # Filter out wildcard results
    filtered = [(sub, ips) for sub, ips in results if not ips.issubset(wildcard_ips)]
    logger.info(f"Brute‑force resolved {len(filtered)} unique subdomains (excluding wildcards).")
    return filtered
