#!/usr/bin/env python3
"""Small helper for listing and scaffolding bundled image prompt templates."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "assets" / "templates"


PURPOSE_TO_TEMPLATE = {
    "portrait": "portrait.txt",
    "product": "product.txt",
    "cinematic-scale": "cinematic-scale.txt",
    "poster-cover": "poster-cover.txt",
    "architecture-interior": "architecture-interior.txt",
    "social-thumbnail": "social-thumbnail.txt",
}


def list_templates() -> str:
    if not TEMPLATE_DIR.exists():
        return "No templates directory found."
    names = sorted(path.name for path in TEMPLATE_DIR.glob("*.txt"))
    return "\n".join(names)


def read_template(name: str) -> str:
    filename = PURPOSE_TO_TEMPLATE.get(name, name)
    path = TEMPLATE_DIR / filename
    if not path.exists():
        available = list_templates() or "none"
        raise SystemExit(f"Template not found: {name}\nAvailable:\n{available}")
    return path.read_text(encoding="utf-8")


def scaffold_template(purpose: str, brief: str, platform: str) -> str:
    template = read_template(purpose)
    header = [
        f"Purpose: {purpose}",
        f"Platform: {platform}",
        f"Brief: {brief}",
        "",
        "Fill the bracketed fields, then run scripts/prompt_lint.py on the finished prompt.",
        "",
    ]
    return "\n".join(header) + template


def main() -> int:
    parser = argparse.ArgumentParser(description="Use bundled image prompt templates.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list-templates", help="List bundled template files.")

    show = subparsers.add_parser("show-template", help="Print one template.")
    show.add_argument("name", help="Template filename or purpose alias.")

    scaffold = subparsers.add_parser("scaffold", help="Print a purpose-specific scaffold.")
    scaffold.add_argument("--purpose", required=True, choices=sorted(PURPOSE_TO_TEMPLATE))
    scaffold.add_argument("--brief", required=True, help="User's visual idea.")
    scaffold.add_argument("--platform", default="portable", help="Target image model/platform.")

    args = parser.parse_args()
    if args.command == "list-templates":
        print(list_templates())
        return 0
    if args.command == "show-template":
        print(read_template(args.name))
        return 0
    if args.command == "scaffold":
        print(scaffold_template(args.purpose, args.brief, args.platform))
        return 0

    parser.print_help(sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
