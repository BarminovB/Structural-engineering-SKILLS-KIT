"""Test configuration for the pilot.

The package under test and the independent reference module are put on the
path so that the tests run from the repository root without installation.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "verification"))
