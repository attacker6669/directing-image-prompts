#!/usr/bin/env python3
"""Lint AI image-generation prompts for missing visual controls."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


CATEGORY_PATTERNS = {
    "camera": [
        r"\bcamera\b",
        r"\blens\b",
        r"\b\d{2,3}mm\b",
        r"\btelephoto\b",
        r"\bwide-angle\b",
        r"\blow-angle\b",
        r"\bhigh-angle\b",
        r"\bmacro\b",
        r"\bdepth of field\b",
        r"\bfocus(?:ed|es|ing)?\b",
        r"\bshot\b",
        r"\bview\b",
    ],
    "composition": [
        r"\bcomposition\b",
        r"\bframe\b",
        r"\bforeground\b",
        r"\bmidground\b",
        r"\bbackground\b",
        r"\bcenter(?:ed)?\b",
        r"\bleft\b",
        r"\bright\b",
        r"\btop\b",
        r"\bbottom\b",
        r"\bnegative space\b",
        r"\bthirds?\b",
        r"\bfills?\b",
        r"\boccup(?:y|ies|ying)\b",
    ],
    "scale": [
        r"\bscale anchor\b",
        r"\bscale anchors\b",
        r"\bhuman\b",
        r"\bperson\b",
        r"\bpeople\b",
        r"\bwarrior\b",
        r"\bvehicle\b",
        r"\bdoor\b",
        r"\bwindow\b",
        r"\bhand\b",
        r"\btiny\b",
        r"\bsmall\b",
        r"\bminiature\b",
        r"\bfour-fifths\b",
        r"\bthree-quarters\b",
    ],
    "material": [
        r"\bmaterial\b",
        r"\btexture\b",
        r"\bsurface\b",
        r"\bmatte\b",
        r"\bglossy\b",
        r"\bwet\b",
        r"\bdry\b",
        r"\bmetal(?:lic)?\b",
        r"\bmineral\b",
        r"\bfabric\b",
        r"\btranslucent\b",
        r"\beroded\b",
        r"\bcracked\b",
        r"\brough\b",
        r"\bstrata\b",
    ],
    "environment": [
        r"\benvironment\b",
        r"\blocation\b",
        r"\bdesert\b",
        r"\bstudio\b",
        r"\broom\b",
        r"\bforest\b",
        r"\bcity\b",
        r"\bsky\b",
        r"\bhorizon\b",
        r"\bweather\b",
        r"\bstorm\b",
        r"\bfog\b",
        r"\bsmoke\b",
        r"\bsandstorm\b",
        r"\blandscape\b",
        r"\bbackground\b",
    ],
    "lighting": [
        r"\blight(?:ing)?\b",
        r"\bsunlight\b",
        r"\bshadow\b",
        r"\brim light\b",
        r"\bbacklight\b",
        r"\bside light\b",
        r"\bsoft\b",
        r"\bhard\b",
        r"\bdiffus(?:e|ed|ion)\b",
        r"\bexposure\b",
        r"\bbloom\b",
        r"\bglow\b",
        r"\breflection\b",
    ],
    "color_finish": [
        r"\bcolor\b",
        r"\bpalette\b",
        r"\bsaturation\b",
        r"\bcontrast\b",
        r"\bgrain\b",
        r"\bphotoreal\b",
        r"\bcinematic\b",
        r"\bwatercolor\b",
        r"\billustration\b",
        r"\bwarm\b",
        r"\bcool\b",
        r"\bmonochrome\b",
        r"\bblack and white\b",
    ],
    "negative_constraints": [
        r"\bnegative\b",
        r"\bno\b",
        r"\bavoid\b",
        r"\bwithout\b",
        r"\bexclude\b",
        r"\bnot\b",
    ],
}


SUGGESTIONS = {
    "camera": "Add camera height, angle, lens/focal length, shot scale, and focus target.",
    "composition": "Add frame placement, foreground/midground/background, and subject proportions.",
    "scale": "Add a familiar scale anchor or measured frame ratio.",
    "material": "Add physical surface and texture terms such as matte, wet, mineral, fabric, or eroded.",
    "environment": "Add location, atmosphere, visible boundaries, and important absences.",
    "lighting": "Add source direction, light quality, scattering, bounce, rim light, or exposure behavior.",
    "color_finish": "Add palette, saturation, contrast, grain, medium, or realism level.",
    "negative_constraints": "Add a specific negative prompt or absence rules for likely failures.",
}


STABLE_DIFFUSION_PLATFORMS = {"stable-diffusion", "sd", "sdxl", "flux"}


def has_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)


def detect_contradictions(text: str) -> list[str]:
    lowered = text.lower()
    contradictions = []

    if "wide-angle" in lowered and "telephoto" in lowered:
        contradictions.append("wide-angle telephoto")
    if "shallow depth of field" in lowered and (
        "everything in sharp focus" in lowered or "everything sharp" in lowered
    ):
        contradictions.append("shallow depth of field with everything sharp")
    if "no sky" in lowered and ("cloud" in lowered or "clouds" in lowered):
        contradictions.append("no sky with clouds")
    if "no text" in lowered and re.search(r'"[^"]+"', text):
        contradictions.append("no text with quoted text")
    if "black and white" in lowered and ("vibrant color" in lowered or "vibrant colors" in lowered):
        contradictions.append("black and white with vibrant colors")
    if "minimalist" in lowered and ("highly detailed" in lowered or "ultra detailed" in lowered):
        contradictions.append("minimalist with ultra detail")

    return contradictions


def lint_prompt(text: str, platform: str = "portable") -> dict:
    normalized_platform = platform.strip().lower()
    present = [
        category
        for category, patterns in CATEGORY_PATTERNS.items()
        if has_any(text, patterns)
    ]
    missing = [category for category in CATEGORY_PATTERNS if category not in present]
    contradictions = detect_contradictions(text)

    if normalized_platform in STABLE_DIFFUSION_PLATFORMS and "negative_constraints" in missing:
        platform_suggestions = [
            "Stable Diffusion, SDXL, and Flux workflows usually benefit from a specific negative prompt."
        ]
    else:
        platform_suggestions = []

    score = round((len(present) / len(CATEGORY_PATTERNS)) * 100)
    score = max(0, score - 15 * len(contradictions))
    passes = score >= 80 and not contradictions and not (
        normalized_platform in STABLE_DIFFUSION_PLATFORMS
        and "negative_constraints" in missing
    )

    suggestions = [SUGGESTIONS[item] for item in missing]
    suggestions.extend(platform_suggestions)

    return {
        "passes": passes,
        "score": score,
        "platform": normalized_platform,
        "present_categories": present,
        "missing_categories": missing,
        "contradictions": contradictions,
        "suggestions": suggestions,
    }


def read_prompt(args: argparse.Namespace) -> str:
    if args.text:
        return args.text
    if args.file:
        return Path(args.file).read_text(encoding="utf-8")
    return sys.stdin.read()


def format_human(report: dict) -> str:
    lines = [
        f"Passes: {report['passes']}",
        f"Score: {report['score']}",
        f"Platform: {report['platform']}",
        "Present: " + (", ".join(report["present_categories"]) or "none"),
        "Missing: " + (", ".join(report["missing_categories"]) or "none"),
        "Contradictions: " + (", ".join(report["contradictions"]) or "none"),
    ]
    if report["suggestions"]:
        lines.append("Suggestions:")
        lines.extend(f"- {item}" for item in report["suggestions"])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Lint image-generation prompts.")
    parser.add_argument("--text", help="Prompt text to lint.")
    parser.add_argument("--file", help="UTF-8 text file containing a prompt.")
    parser.add_argument(
        "--platform",
        default="portable",
        help="Target platform: portable, midjourney, stable-diffusion, sdxl, flux, dall-e, openai.",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    args = parser.parse_args()

    prompt = read_prompt(args).strip()
    if not prompt:
        parser.error("Provide --text, --file, or stdin prompt content.")

    report = lint_prompt(prompt, args.platform)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_human(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
