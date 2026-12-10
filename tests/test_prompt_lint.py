import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "prompt_lint.py"


SCENES = {
    "cinematic": (
        "电影级写实的沙漠黄昏，低机位仰拍，石门占画面上方三分之二，前景的旅人作为尺度参照。"
        "粗糙岩石被沙尘笼罩，逆光勾出轮廓，暖色调，避免水印。"
    ),
    "game": (
        "游戏概念图，采用35mm俯拍，角色居中，车辆作为比例参照，磨砂metal外壳，"
        "废墟笼罩薄雾，冷色调rim light勾边，负面提示词：水印。"
    ),
    "science": (
        "科研示意图，正交投影，齿轮剖面居中，占画面70%，标尺为10毫米。"
        "拉丝金属，纯白背景，均匀漫射光，蓝灰配色，不要水印。"
    ),
}


def run_lint(text, platform="portable"):
    result = subprocess.run(
        [
            sys.executable,
            "-X",
            "utf8",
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

    def test_complete_chinese_and_mixed_scenes(self):
        for scene, prompt in SCENES.items():
            with self.subTest(scene=scene):
                report = run_lint(prompt, "sdxl")
                self.assertTrue(report["passes"], report)
                self.assertEqual(report["score"], 100)
                self.assertEqual(report["missing_categories"], [])
                self.assertEqual(report["contradictions"], [])

    def test_equivalent_prompts_give_the_same_report(self):
        english = run_lint(
            "Low-angle camera, foreground, tiny person, matte metal, desert, sunlight, cinematic, no logo."
        )
        chinese = run_lint("低角度仰拍，前景，微小的人物，哑光金属，沙漠，阳光，电影感，无标志。")
        mixed = run_lint(
            "采用８５ｍｍ拍摄，主体centered放置，旁有tiny人物，表壳matte质感，"
            "沙漠中有sunlight照射，整体cinematic风格，避免logo。"
        )
        self.assertEqual(chinese, english)
        self.assertEqual(mixed, english)

    def test_individual_controls_and_word_boundaries(self):
        cases = {
            "用３５ｍｍ拍摄": ["camera"],
            "正交剖视图": ["camera"],
            "按三分法排列": ["composition"],
            "占画面７０％": ["composition", "scale"],
            "五分之四": ["scale"],
            "外壳METAL拉花": ["material"],
            "城市废墟": ["environment"],
            "从右后方打rim light勾边": ["lighting"],
            "从右后方打光": ["lighting"],
            "低饱和度，胶片颗粒": ["color_finish"],
            "无水印": ["negative_constraints"],
            "反向提示词：畸变": ["negative_constraints"],
            "负面情绪，反向旋转": [],
            "无人机飞过无边无际的花海，设计无限精彩": [],
            "无缝贴图，highlighted，cameraman，smalltalk": [],
            "好看，震撼，史诗级，超多细节": [],
        }
        for prompt, categories in cases.items():
            with self.subTest(prompt=prompt):
                self.assertEqual(run_lint(prompt)["present_categories"], categories)

    def test_scale_bars_are_not_focal_lengths(self):
        for prompt in ("带10mm标尺", "标尺为１０ ｍｍ", "直径 50 mm", "10mm scale bar"):
            with self.subTest(prompt=prompt):
                self.assertEqual(run_lint(prompt)["present_categories"], ["scale"])
        self.assertEqual(run_lint("用85mm拍摄直径50mm的圆片")["present_categories"], ["camera", "scale"])

    def test_negative_blocks_and_negative_space(self):
        report = run_lint("负面提示词：广角、前景、小人、金属、森林、逆光、黑白")
        self.assertEqual(report["present_categories"], ["negative_constraints"])
        report = run_lint("Negative: telephoto\n正向提示词：广角，薄雾。")
        self.assertEqual(report["present_categories"], ["camera", "environment", "negative_constraints"])
        self.assertEqual(report["contradictions"], [])
        report = run_lint("Negative space, matte metal, sunlight. 负面提示词：", "flux")
        self.assertEqual(report["present_categories"], ["composition", "material", "lighting"])
        self.assertIn("negative_constraints", report["missing_categories"])

    def test_bilingual_contradictions(self):
        cases = {
            "wide-angle telephoto": ("广角与长焦", "用wide-angle长焦拍摄"),
            "shallow depth of field with everything sharp": (
                "浅景深，所有物体都清晰", "everything sharp，浅景深",
            ),
            "no sky with clouds": ("不要天空，布满乌云", "no sky，飘着白云", "天空不可见，几朵云飘过"),
            "no text with quoted text": ("无文字，标题为“春日”", "写上「SPRING」，no text"),
            "black and white with vibrant colors": ("黑白照片，色彩鲜艳", "黑白，vibrant colors"),
            "minimalist with ultra detail": ("极简主义，超高细节", "minimalist风格，细节极其丰富"),
        }
        for label, prompts in cases.items():
            for prompt in prompts:
                with self.subTest(prompt=prompt):
                    self.assertEqual(run_lint(prompt)["contradictions"], [label])

    def test_duplicate_languages_penalized_once(self):
        report = run_lint(SCENES["cinematic"] + "广角 wide-angle，长焦 telephoto。")
        self.assertEqual(report["contradictions"], ["wide-angle telephoto"])
        self.assertEqual(report["score"], 85)
        self.assertFalse(report["passes"])

    def test_all_english_conflicts_keep_original_order_and_score_floor(self):
        report = run_lint(
            'Wide-angle telephoto, shallow depth of field, everything sharp, '
            'no sky, clouds, no text, title "NIGHT", black and white, vibrant colors, '
            'minimalist, highly detailed.'
        )
        self.assertEqual(report["contradictions"], [
            "wide-angle telephoto", "shallow depth of field with everything sharp",
            "no sky with clouds", "no text with quoted text",
            "black and white with vibrant colors", "minimalist with ultra detail",
        ])
        self.assertEqual(report["score"], 0)
        self.assertFalse(report["passes"])

    def test_exclusions_are_not_requested_features(self):
        for prompt in (
            "低机位广角拍摄，避免使用长焦。",
            "不要天空和云朵，无文字，无水印。",
            "无天空，无云，保留地面。",
            "正向提示词：广角，浅景深，黑白。\n负面提示词：长焦，全景深，鲜艳色彩。",
            "Wide-angle shot. Negative: telephoto, logo.",
            "极简构图 --no ultra detailed, logo",
            "应力云图，白底，不显示天空。",
            "标题写上“夏天”，不要其他文字。",
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(run_lint(prompt)["contradictions"], [])

    def test_negative_block_can_exclude_a_requested_feature(self):
        clouds = run_lint("白云飘过。\nNegative: sky")
        title = run_lint('标题为"DATA"。反向提示词：水印，文字')
        self.assertEqual(clouds["contradictions"], ["no sky with clouds"])
        self.assertEqual(title["contradictions"], ["no text with quoted text"])

    def test_negative_gate_for_chinese(self):
        prompt = SCENES["science"].split("，不要")[0]
        self.assertTrue(run_lint(prompt)["passes"])
        for platform in ("sd", "sdxl", "stable-diffusion", "flux"):
            with self.subTest(platform=platform):
                report = run_lint(prompt, platform)
                self.assertEqual(report["missing_categories"], ["negative_constraints"])
                self.assertFalse(report["passes"])
                self.assertTrue(run_lint(prompt + "\n负面：水印", platform)["passes"])

    def test_utf8_file_and_stdin_match_text(self):
        prompt = SCENES["game"]
        expected = run_lint(prompt)
        command = [sys.executable, "-X", "utf8", str(SCRIPT), "--json"]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "提示词.txt"
            path.write_text(prompt, encoding="utf-8")
            for args in ([], ["--file", str(path)]):
                with self.subTest(args=args):
                    result = subprocess.run(
                        command + args, input=prompt if not args else "",
                        capture_output=True, encoding="utf-8", check=True,
                    )
                    self.assertEqual(json.loads(result.stdout), expected)


if __name__ == "__main__":
    unittest.main()
