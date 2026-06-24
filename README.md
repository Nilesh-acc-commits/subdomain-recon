# 🔍 Subdomain Recon Tool

> ⚠️ **Authorized use only.** Only scan domains you own or have **explicit written permission** to test. Unauthorized scanning is illegal and may violate computer crime laws.

---

## 📖 Overview

A comprehensive, asynchronous subdomain reconnaissance tool built with Python. It combines passive enumeration, active DNS brute-forcing, HTTP service probing, subdomain takeover detection, and beautiful HTML report generation — all in a single streamlined CLI workflow.

---

## ✨ Features

- 🌐 **Passive Enumeration** — Discovers subdomains without sending traffic to the target
- 💥 **DNS Brute-Force** — Resolves subdomains from a customisable wordlist using async DNS queries
- 🌍 **HTTP Probing** — Checks which discovered subdomains have live HTTP/HTTPS services
- 🚨 **Subdomain Takeover Detection** — Identifies dangling DNS records vulnerable to takeover
- 📊 **HTML Report Generation** — Generates a detailed, timestamped HTML report for each scan
- ⚡ **Async & Concurrent** — Built with `asyncio` for fast, concurrent DNS and HTTP operations
- 🎨 **Coloured CLI Output** — Clear, colour-coded progress output via `colorama`

---

## 🔄 Scan Workflow

```
Target Domain
     │
     ├─── [1/5] Passive Enumeration   → finds subdomains without touching target
     ├─── [2/5] DNS Brute-Force       → resolves subdomains from wordlist
     ├─── [3/5] HTTP Probing          → checks for live web services
     ├─── [4/5] Takeover Detection    → flags dangling/vulnerable DNS records
     └─── [5/5] HTML Report           → saves full findings to reports/
```

---

## 📁 Project Structure

```
subdomain-recon/
├── main.py              # CLI entry point — orchestrates the full scan workflow
├── config.py            # Configurable timeouts, concurrency limits, retry settings
├── requirements.txt     # Python dependencies
├── modules/
│   ├── passive.py       # Passive subdomain enumeration
│   ├── bruteforce.py    # Async DNS brute-force resolver
│   ├── prober.py        # Async HTTP/HTTPS service prober
│   ├── takeover.py      # Subdomain takeover vulnerability checker
│   └── reporter.py      # Jinja2-based HTML report generator
├── wordlists/
│   └── subdomains.txt   # Default DNS brute-force wordlist
└── reports/             # Auto-generated HTML reports (per scan)
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/Nilesh-acc-commits/subdomain-recon.git
cd subdomain-recon

# Install dependencies
pip install -r requirements.txt
```

---

## 💻 Usage

### Basic Scan

```bash
python main.py -t example.com
```

### Passive Only (no DNS brute-force)

```bash
python main.py -t example.com --passive-only
```

### Custom Wordlist

```bash
python main.py -t example.com -w /path/to/wordlist.txt
```

### Custom Output Directory

```bash
python main.py -t example.com -o ./my-reports
```

### Full Example

```bash
python main.py -t example.com -w wordlists/subdomains.txt -o ./reports
```

---

## ⚙️ CLI Arguments

| Argument | Short | Default | Description |
|---|---|---|---|
| `--target` | `-t` | *(required)* | Target domain to scan (e.g. `example.com`) |
| `--wordlist` | `-w` | `wordlists/subdomains.txt` | Path to custom brute-force wordlist |
| `--passive-only` | — | `False` | Skip the DNS brute-force stage |
| `--output` | `-o` | `./reports` | Directory to save HTML reports |

---

## ⚙️ Configuration (`config.py`)

| Constant | Default | Description |
|---|---|---|
| `DNS_TIMEOUT` | `3` | Seconds before a DNS query times out |
| `HTTP_TIMEOUT` | `5` | Seconds before an HTTP probe times out |
| `MAX_CONCURRENT_DNS` | `50` | Max parallel DNS resolution tasks |
| `MAX_CONCURRENT_HTTP` | `30` | Max parallel HTTP probing tasks |
| `RETRY_ATTEMPTS` | `3` | Number of retries on failed queries |

---

## 📦 Dependencies

| Package | Version | Purpose |
|---|---|---|
| `dnspython` | 2.6.1 | Async DNS resolution |
| `requests` | 2.32.3 | HTTP probing |
| `Jinja2` | 3.1.4 | HTML report templating |
| `colorama` | 0.4.6 | Coloured CLI output |
| `aiohttp` | 3.9.5 | Async HTTP client |

Install all with:

```bash
pip install -r requirements.txt
```

---

## 📄 Output

Each scan generates a timestamped HTML report:

```
reports/report_example.com_20260624_123456.html
```

The report includes:
- 🔢 Total subdomains discovered
- ✅ Live HTTP services (with status codes)
- 🚨 Takeover candidates with affected DNS records
- 📅 Scan timestamp and target info

---

## ⚖️ Legal & Ethical Notice

This tool is built for **security professionals, bug bounty hunters, and students** doing authorized testing.

- ❌ Do **not** scan domains you don't own or lack permission to test
- ❌ Do **not** use findings for malicious purposes
- ✅ Do use this for CTFs, bug bounties, and authorized penetration tests
- ✅ Always get **written permission** before scanning any target

---

## 📜 License

This project is open-source and available under the [MIT License](LICENSE).
