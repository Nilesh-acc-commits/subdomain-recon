'''Reporting module – renders HTML report using Jinja2.'''
import os
import datetime
import logging
from typing import List, Dict, Set

from jinja2 import Environment, FileSystemLoader, select_autoescape

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

def _load_template(template_dir: str, template_name: str):
    """Load Jinja2 template from *template_dir*.
    Returns a Template object.
    """
    env = Environment(
        loader=FileSystemLoader(template_dir),
        autoescape=select_autoescape(['html', 'xml']),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    return env.get_template(template_name)

def generate_report(
    target: str,
    subdomains: Set[str],
    probe_results: List[Dict],
    takeover_candidates: List[str],
    output_path: str,
) -> None:
    """Render the final HTML report.

    Parameters
    ----------
    target: str
        The scanned domain.
    subdomains: set[str]
        All discovered sub‑domains (passive + active).
    probe_results: list[dict]
        List of dictionaries returned by ``modules.prober.probe_subdomains``.
    takeover_candidates: list[str]
        Sub‑domains flagged as potentially vulnerable.
    output_path: str
        File path where the HTML report will be written.
    """
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
    template = _load_template(template_dir, 'report.html')

    total_found = len(subdomains)
    live = len([r for r in probe_results if r.get('status')])
    at_risk = len(takeover_candidates)

    rendered = template.render(
        target=target,
        generated=datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
        total_found=total_found,
        live=live,
        at_risk=at_risk,
        subdomains=sorted(subdomains),
        probes=probe_results,
        takeover=takeover_candidates,
    )

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(rendered)
    logger.info(f'HTML report written to {output_path}')
