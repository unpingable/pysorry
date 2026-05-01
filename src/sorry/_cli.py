from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from sorry._scanner import Obligation, scan_paths


def _format_obligation(o: Obligation) -> str:
    lines = [f"  {o.file}:{o.line}:{o.col}  ({o.marker_kind} via {o.target})"]
    lines.append(f"    reason:  {o.reason if o.reason is not None else '<missing>'}")
    lines.append(f"    issue:   {o.issue or 'none'}")
    lines.append(f"    owner:   {o.owner or 'none'}")
    lines.append(f"    expires: {o.expires or 'none'}")
    if o.basis:
        lines.append(f"    basis:   {o.basis}")
    if o.invalid_reason:
        lines.append(f"    invalid: {o.invalid_reason}")
    return "\n".join(lines)


def _print_grouped(obligations: list[Obligation]) -> None:
    buckets: dict[str, list[Obligation]] = {"EXPIRED": [], "INVALID": [], "OPEN": []}
    for o in obligations:
        if o.status == "expired":
            buckets["EXPIRED"].append(o)
        elif o.status == "invalid":
            buckets["INVALID"].append(o)
        else:
            buckets["OPEN"].append(o)

    first = True
    for label in ("EXPIRED", "INVALID", "OPEN"):
        items = buckets[label]
        if not items:
            continue
        if not first:
            print()
        first = False
        print(label)
        for o in items:
            print(_format_obligation(o))


def _resolve_paths(raw: Sequence[str]) -> list[Path]:
    paths = [Path(p) for p in raw]
    missing = [p for p in paths if not p.exists()]
    if missing:
        for p in missing:
            print(f"sorry: path not found: {p}", file=sys.stderr)
        sys.exit(2)
    return paths


def _cmd_list(args: argparse.Namespace) -> int:
    obligations = scan_paths(_resolve_paths(args.paths))
    if not obligations:
        print("No obligations found.")
        return 0
    print(f"Found {len(obligations)} obligation(s).")
    print()
    _print_grouped(obligations)
    return 0


def _cmd_check(args: argparse.Namespace) -> int:
    obligations = scan_paths(_resolve_paths(args.paths))
    if not obligations:
        print("Clean: no obligations.")
        return 0
    print(f"Found {len(obligations)} unresolved obligation(s).")
    print()
    _print_grouped(obligations)
    print()
    print("Build failed: unresolved obligations remain.")
    return 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sorry",
        description="Mark unfinished Python code as structured debt.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List obligations. Always exits 0.")
    p_list.add_argument("paths", nargs="+")
    p_list.set_defaults(func=_cmd_list)

    p_check = sub.add_parser("check", help="Fail (exit 1) if any obligation exists.")
    p_check.add_argument("paths", nargs="+")
    p_check.set_defaults(func=_cmd_check)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
