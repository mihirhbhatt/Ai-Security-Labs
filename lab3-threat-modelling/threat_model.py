#!/usr/bin/env python3
"""Guided CLI for creating a SupportFlow threat-model worksheet."""

import argparse
import csv
import sys
from pathlib import Path

WORKSHEET = Path(__file__).with_name("threat-model-worksheet.csv")
DEFAULT_OUTPUT = Path(__file__).with_name("threat-model-results.csv")
HEADERS = (
    "ID",
    "Component/Flow",
    "STRIDE Category",
    "Threat Scenario (attacker + action + impact)",
    "OWASP LLM (2025)",
    "MITRE ATLAS",
    "Existing Controls",
    "Gap / Missing Control",
    "Risk (H/M/L)",
    "Mitigation (deterministic first)",
    "Owner",
    "Status",
)
STRIDE_CATEGORIES = ("S", "T", "R", "I", "D", "E")
RISKS = ("H", "M", "L")
STATUSES = ("Open", "In progress", "Mitigated", "Accepted")


def parse_stride(value: str) -> str:
    """Validate comma-separated STRIDE initials and return a normalized value."""
    categories = [part.strip().upper() for part in value.split(",") if part.strip()]
    if not categories or any(category not in STRIDE_CATEGORIES for category in categories):
        raise ValueError("use one or more of S, T, R, I, D, E, separated by commas")
    return "/".join(dict.fromkeys(categories))


def parse_choice(value: str, choices: tuple[str, ...], field: str) -> str:
    """Validate a case-insensitive choice and return its canonical spelling."""
    for choice in choices:
        if value.strip().casefold() == choice.casefold():
            return choice
    raise ValueError(f"{field} must be one of: {', '.join(choices)}")


def build_row(index: int, values: dict[str, str]) -> dict[str, str]:
    """Build a worksheet row with a generated ID and validated categories."""
    row = {header: values.get(header, "").strip() for header in HEADERS}
    row["ID"] = f"T-{index:02d}"
    row["STRIDE Category"] = parse_stride(row["STRIDE Category"])
    row["Risk (H/M/L)"] = parse_choice(row["Risk (H/M/L)"], RISKS, "risk")
    row["Status"] = parse_choice(row["Status"], STATUSES, "status")
    return row


def write_worksheet(output: Path, rows: list[dict[str, str]], overwrite: bool = False) -> None:
    """Write rows using the provided worksheet's schema without replacing it."""
    if output.resolve() == WORKSHEET.resolve():
        raise ValueError("output must not overwrite the blank worksheet template")
    if output.exists() and not overwrite:
        raise FileExistsError(f"{output} already exists; choose another path or pass --overwrite")

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(rows)


def prompt_text(label: str, required: bool = False) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value or not required:
            return value
        print("This field is required.")


def prompt_value(label: str, choices: tuple[str, ...], field: str) -> str:
    print(f"{label} ({', '.join(choices)})")
    while True:
        try:
            value = input("> ").strip()
            return parse_choice(value, choices, field)
        except ValueError as error:
            print(error)


def prompt_stride() -> str:
    print("STRIDE category (S=Spoofing, T=Tampering, R=Repudiation,")
    print("I=Information disclosure, D=Denial of service, E=Elevation of privilege)")
    while True:
        try:
            return parse_stride(input("Enter initials separated by commas: "))
        except ValueError as error:
            print(error)


def collect_row(index: int) -> dict[str, str]:
    print(f"\nThreat {index}")
    values = {
        "Component/Flow": prompt_text("Component or data flow", required=True),
        "STRIDE Category": prompt_stride(),
        "Threat Scenario (attacker + action + impact)": prompt_text(
            "Threat scenario (attacker, action, impact)", required=True
        ),
        "OWASP LLM (2025)": prompt_text("OWASP LLM category (optional)"),
        "MITRE ATLAS": prompt_text("MITRE ATLAS technique (optional)"),
        "Existing Controls": prompt_text("Existing controls (optional)"),
        "Gap / Missing Control": prompt_text("Gap or missing control (optional)"),
        "Risk (H/M/L)": prompt_value("Risk", RISKS, "risk"),
        "Mitigation (deterministic first)": prompt_text(
            "Mitigation (deterministic first)", required=True
        ),
        "Owner": prompt_text("Owner (optional)"),
        "Status": prompt_value("Status", STATUSES, "status"),
    }
    return build_row(index, values)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a guided STRIDE threat model in the Lab 3 worksheet format."
    )
    parser.add_argument("--count", type=int, default=10, help="number of threats to enter (default: 10)")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"CSV output path (default: {DEFAULT_OUTPUT.name})",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace the output file if it already exists",
    )
    args = parser.parse_args()
    if not 1 <= args.count <= 100:
        parser.error("--count must be between 1 and 100")
    return args


def main() -> int:
    args = parse_args()
    try:
        rows = [collect_row(index) for index in range(1, args.count + 1)]
        write_worksheet(args.output, rows, overwrite=args.overwrite)
    except (OSError, ValueError) as error:
        print(f"Could not create threat model: {error}", file=sys.stderr)
        return 1
    print(f"\nSaved {len(rows)} threat(s) to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
