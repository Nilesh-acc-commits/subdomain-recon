#!/usr/bin/env python3
"""Main entry point for Subdomain Recon Tool.

Provides CLI to run passive discovery, DNS brute‑forcing, HTTP probing,
subdomain takeover detection, and HTML reporting.
"""

import argparse
import sys
import os
import signal
import datetime
from pathlib import Path
from colorama import init, Fore, Style
from config import DNS_TIMEOUT, HTTP_TIMEOUT, MAX_CONCURRENT_DNS, MAX_CONCURRENT_HTTP, RETRY_ATTEMPTS

# Local imports
from modules import passive, bruteforce, prober, takeover, reporter

init(autoreset=True)

DISCLAIMER = """\
WARNING: Only scan domains you own or have explicit permission to test. Unauthorized scanning is illegal.
"""

def confirm_prompt():
    """Prompt user for confirmation before proceeding."""
    while True:
        choice = input("Do you wish to continue? (y/n): ").strip().lower()
        if choice in {"y", "yes"}:
            return True
        if choice in {"n", "no"}:
            return False
        print("Please answer with 'y' or 'n'.")

def handle_sigint(signum, frame):
    print(f"\n{Fore.RED}Interrupted by user. Exiting gracefully...{Style.RESET_ALL}")
    sys.exit(0)

signal.signal(signal.SIGINT, handle_sigint)

def parse_args():
    parser = argparse.ArgumentParser(description="Subdomain Reconnaissance Tool")
    parser.add_argument("-t", "--target", required=True, help="Target domain (e.g., example.com)")
    parser.add_argument("-w", "--wordlist", help="Custom wordlist path (default: wordlists/subdomains.txt)")
    parser.add_argument("--passive-only", action="store_true", help="Skip brute‑force stage")
    parser.add_argument("-o", "--output", default="./reports", help="Output directory for HTML report")
    return parser.parse_args()

async def run_workflow(args):
    target = args.target.strip()
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    print(Fore.CYAN + "\n=== Subdomain Recon Tool ===")
    print(Fore.YELLOW + DISCLAIMER)
    if not confirm_prompt():
        print(Fore.RED + "User aborted the scan.")
        return

    # 1. Passive enumeration
    print(Fore.GREEN + "\n[1/5] Running passive enumeration...")
    passive_subs = passive.enumerate_subdomains(target)
    print(Fore.GREEN + f"Found {len(passive_subs)} subdomains (passive).")

    # 2. Brute‑force (optional)
    active_subs = []
    if not args.passive_only:
        print(Fore.GREEN + "\n[2/5] Starting DNS brute-force...")
        wordlist_path = Path(args.wordlist) if args.wordlist else Path(__file__).parent / "wordlists" / "subdomains.txt"
        active_subs = await bruteforce.brute_force(target, str(wordlist_path))
        print(Fore.GREEN + f"Resolved {len(active_subs)} subdomains (active).")
    else:
        print(Fore.YELLOW + "Skipping brute‑force as per flag.")

    # Merge subdomains
    all_subdomains = set(passive_subs)
    all_subdomains.update([s for s, _ in active_subs])

    # 3. HTTP probing
    print(Fore.GREEN + "\n[3/5] Probing live HTTP services...")
    probe_results = await prober.probe_subdomains(list(all_subdomains))
    print(Fore.GREEN + f"Probed {len(probe_results)} subdomains (live).")

    # 4. Takeover detection
    print(Fore.GREEN + "\n[4/5] Checking for possible subdomain takeovers...")
    takeover_candidates = takeover.check_takeovers(list(all_subdomains))
    print(Fore.GREEN + f"Identified {len(takeover_candidates)} takeover candidates.")

    # 5. Reporting
    print(Fore.GREEN + "\n[5/5] Generating HTML report...")
    timestamp = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    report_path = output_dir / f"report_{target}_{timestamp}.html"
    reporter.generate_report(
        target=target,
        subdomains=all_subdomains,
        probe_results=probe_results,
        takeover_candidates=takeover_candidates,
        output_path=str(report_path),
    )
    print(Fore.CYAN + f"Report saved to {report_path}")
    print(Fore.CYAN + "\n=== Scan Complete ===")

def main():
    args = parse_args()
    import asyncio
    asyncio.run(run_workflow(args))

if __name__ == "__main__":
    main()
