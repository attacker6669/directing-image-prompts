import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "prompt_lint.py"


def run_lint(text, platform="portable"):
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--text",
            text,
            "--platform",
            platform,
            "--json",
        ],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


class PromptLintTests(unittest.TestCase):
    def test_strong_prompt_passes_core_checks(self):
        prompt = (
            "Photoreal cinematic desert scene, low-angle camera near human chest height, "
            "super-telephoto lens compression, shallow depth of field, focus locked on "
            "the colossal circular sandworm mouth filling the upper four-fifths of the frame. "
            "Five small warriors stand along the bottom edge as scale anchors. "
            "The mouth rim is matte, dry, mineral-like, eroded cracked strata, emerging from "
            "an ochre sandstorm with no sky or buildings. Hard sunlight from upper right is "
            "diffused by airborne sand, with weak rim light, warm low-saturation palette, "
            "fine film grain. Negative: no glossy skin, no cartoon style, no logo."
        )

        report = run_lint(prompt)

        self.assertTrue(report["passes"])
        self.assertEqual(report["score"], 100)
        self.assertEqual(report["missing_categories"], [])
        self.assertEqual(report["contradictions"], [])

    def test_weak_prompt_reports_missing_controls(self):
        report = run_lint("A terrifying giant sandworm, cinematic, epic, ultra detailed.")

        self.assertFalse(report["passes"])
        self.assertIn("camera", report["missing_categories"])
        self.assertIn("composition", report["missing_categories"])
        self.assertIn("lighting", report["missing_categories"])
        self.assertIn("negative_constraints", report["missing_categories"])
        self.assertLess(report["score"], 70)

    def test_contradictions_are_detected(self):
        report = run_lint(
            "Wide-angle telephoto portrait, shallow depth of field, everything in sharp focus, "
            "no sky, dramatic clouds, hard sunlight, matte metal surface, negative: logo."
        )

        self.assertFalse(report["passes"])
        self.assertIn("wide-angle telephoto", report["contradictions"])
        self.assertIn("shallow depth of field with everything sharp", report["contradictions"])
        self.assertIn("no sky with clouds", report["contradictions"])

    def test_stable_diffusion_requires_negative_prompt(self):
        report = run_lint(
            "Portrait of a desert warrior, 85mm lens, centered composition, warm rim light, "
            "weathered fabric armor, ochre background.",
            platform="stable-diffusion",
        )

        self.assertFalse(report["passes"])
        self.assertIn("negative_constraints", report["missing_categories"])
        self.assertTrue(any("negative prompt" in item.lower() for item in report["suggestions"]))


if __name__ == "__main__":
    unittest.main()
