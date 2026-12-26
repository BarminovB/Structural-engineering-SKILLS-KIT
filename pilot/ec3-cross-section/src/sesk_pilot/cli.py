"""Command-line interface.

Usage:
    python -m sesk_pilot.cli input.json [--report report.md] [--json]

Exit codes: 0 when the check passes, 1 when it fails, 2 for invalid or
unsupported input.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .check import DesignActions, check_section
from .report import render_report
from .section import ISection


def _build(data: dict) -> tuple[ISection, float, DesignActions]:
    section_data = data["section"]
    section = ISection(
        name=str(section_data.get("name", "unnamed")),
        h=float(section_data["h"]),
        b=float(section_data["b"]),
        tw=float(section_data["tw"]),
        tf=float(section_data["tf"]),
        r=float(section_data["r"]),
    )
    fy = float(data["fy"])
    actions_data = data.get("actions", {})
    actions = DesignActions(
        N_Ed_kN=float(actions_data.get("N_Ed_kN", 0.0)),
        M_y_Ed_kNm=float(actions_data.get("M_y_Ed_kNm", 0.0)),
        V_z_Ed_kN=float(actions_data.get("V_z_Ed_kN", 0.0)),
    )
    return section, fy, actions


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="sesk-pilot-ec3",
        description=(
            "Cross-section resistance check of a rolled I/H section to "
            "EN 1993-1-1:2005 (pilot, not approved for design use)."
        ),
    )
    parser.add_argument("input", type=Path, help="JSON file with section, fy and actions")
    parser.add_argument("--report", type=Path, help="write a Markdown report to this file")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)

    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        section, fy, actions = _build(data)
        result = check_section(section, fy, actions)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    report = render_report(result)
    if args.report is not None:
        args.report.write_text(report, encoding="utf-8")
    if args.json:
        print(json.dumps(asdict(result), indent=2))
    else:
        print(report)
    return 0 if result.status == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
