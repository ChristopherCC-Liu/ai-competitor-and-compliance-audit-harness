"""Module execution hook for `python3 -m competitor_audit`."""

from __future__ import annotations

import sys

from competitor_audit.cli import main

if __name__ == "__main__":
    sys.exit(main())
