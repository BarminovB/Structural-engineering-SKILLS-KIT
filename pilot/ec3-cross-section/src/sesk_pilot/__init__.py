"""SESK pilot: cross-section resistance of rolled I/H sections to EN 1993-1-1.

The package is a validation vehicle for the Skills Kit. It is not an approved
design tool: see ``verification/verification_report.md`` for its status.
"""

from .check import CheckResult, DesignActions, check_section
from .classification import Classification, classify, epsilon
from .report import render_report
from .section import ISection, SectionProperties, properties

__all__ = [
    "CheckResult",
    "Classification",
    "DesignActions",
    "ISection",
    "SectionProperties",
    "check_section",
    "classify",
    "epsilon",
    "properties",
    "render_report",
]

__version__ = "0.1.0"
