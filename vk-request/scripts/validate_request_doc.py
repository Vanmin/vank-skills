#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


REQUIRED_SECTIONS = [
    "0. META RULES",
    "1. PROJECT CONFIG",
    "2. SYSTEM ARCHITECTURE",
    "3. EXECUTION MODEL",
    "4. GLOBAL STATE",
    "5. AGENT DEFINITIONS",
    "6. PHASE STRATEGY",
    "7. TASK DAG",
    "8. TASK TEMPLATE",
    "9. SKILL SYSTEM",
    "10. FAILURE HANDLING",
    "11. CONSTRAINT SYSTEM",
    "12. VALIDATION SYSTEM",
    "13. SUCCESS CRITERIA",
    "14. EXECUTION START",
]

ASSUMPTION_MARKERS = ("ASSUMPTION:", "TBD")
PLACEHOLDER_RE = re.compile(r"<<[^>\n]+>>")
ALLOWED_PLACEHOLDERS = {
    "<<MULTI-AGENT CODING ORCHESTRATION TEMPLATE V3-FINAL>>",
}
HISTORY_START = "<!-- vk:history:start -->"
HISTORY_END = "<!-- vk:history:end -->"


def current_document_text(text: str) -> str:
    """Validate current DSL only; historical diffs can contain old errors."""
    if text.startswith("---\n"):
        parts = text.split("\n---\n", 1)
        if len(parts) == 2:
            text = parts[1]
    return text.split("\n" + HISTORY_START, 1)[0]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate a generated request DSL document."
    )
    parser.add_argument("path", help="Markdown file path, or - to validate stdin.")
    parser.add_argument(
        "--max-placeholders",
        type=int,
        default=0,
        help="Maximum number of unresolved <<PLACEHOLDER>> entries allowed.",
    )
    return parser.parse_args()


def validate_structure(text: str) -> list[str]:
    """Only chapter headings inside the template can satisfy its structure."""
    errors = []
    starts = list(re.finditer(r"^\s*SYSTEM:", text, re.M))
    ends = list(re.finditer(r"^[ \t]*END TEMPLATE[ \t]*$", text, re.M))
    if len(starts) != 1 or len(ends) != 1:
        return ["expected one SYSTEM: start and one END TEMPLATE line"]
    if starts[0].start() >= ends[0].start():
        return ["END TEMPLATE must follow SYSTEM:"]
    body = text[starts[0].end():ends[0].start()]
    positions = []
    for section in REQUIRED_SECTIONS:
        heading = r"^[ \t]*(?:#{1,6}[ \t]+)?" + re.escape(section) + r"(?:[ \t]+\([^\n]*\))?[ \t]*$"
        matches = list(re.finditer(heading, body, re.M))
        if not matches:
            errors.append(f"missing chapter: {section}")
        elif len(matches) > 1:
            errors.append(f"duplicate chapter: {section}")
        else:
            positions.append(matches[0].start())
    if positions != sorted(positions):
        errors.append("chapter order is not 0 through 14")
    return errors


def validate_text(text: str, max_placeholders: int = 0) -> tuple[list[str], list[str]]:
    text = current_document_text(text)
    failures = validate_structure(text)
    warnings: list[str] = []

    placeholders = [
        match for match in PLACEHOLDER_RE.findall(text) if match not in ALLOWED_PLACEHOLDERS
    ]
    if len(placeholders) > max_placeholders:
        failures.append(
            "unreplaced placeholders: "
            + ", ".join(placeholders[:10])
            + (" ..." if len(placeholders) > 10 else "")
        )

    if not any(marker in text for marker in ASSUMPTION_MARKERS):
        warnings.append(
            "No `ASSUMPTION:` / `TBD` marker found. If the original request was incomplete, confirm nothing was invented."
        )

    return failures, warnings


def main() -> int:
    args = parse_args()
    path = None if args.path == "-" else Path(args.path).resolve()
    try:
        text = sys.stdin.read() if path is None else path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print("VALIDATION_STATUS=FAIL")
        print(f"FAIL: {error}")
        return 1

    failures, warnings = validate_text(text, args.max_placeholders)
    status = "PASS" if not failures else "FAIL"
    print(f"VALIDATION_STATUS={status}")
    print(f"FILE={path or '<stdin>'}")
    print(f"FAILURE_COUNT={len(failures)}")
    print(f"WARNING_COUNT={len(warnings)}")

    for failure in failures:
        print(f"FAIL: {failure}")
    for warning in warnings:
        print(f"WARN: {warning}")

    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
