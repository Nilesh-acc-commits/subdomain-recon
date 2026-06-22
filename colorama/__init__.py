# Minimal stub of the 'colorama' package to satisfy imports without external dependency.
# It provides the same symbols used in the tool (init, Fore, Style) but does not apply any coloring.

def init(autoreset: bool = False):
    """No‑op initialization function.
    The real ``colorama.init`` sets up Windows console handling; here we simply ignore.
    """
    return None

class _Dummy:
    """Base class that returns empty strings for any attribute access.
    This mimics the colour constants (e.g., ``Fore.RED``) without emitting ANSI codes.
    """
    def __getattr__(self, name):
        return ""

# Public objects matching the real package API
Fore = _Dummy()
Style = _Dummy()

__all__ = ["init", "Fore", "Style"]
