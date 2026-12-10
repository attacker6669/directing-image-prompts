#!/usr/bin/env python3
"""Lint AI image-generation prompts for missing visual controls."""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


# ASCII word boundaries keep "35mm" visible in "用35mm拍摄", without matching
# "light" in "highlighted". Chinese phrases don't need word separators.
FLAGS = re.IGNORECASE | re.ASCII
NEGATION = (
    r"\b(?:no|avoid|without|exclude|not)\b|避免|禁止|排除|去掉|去除|移除|不得|严禁|没有|"
    r"不(?:含|带|要|用|加|画|显示|出现|添加|允许|需要|包含|展示|保留|可见|可有|可出现|入镜)|"
    # Restrict 无 so words like 无人机 and 无限 don't satisfy the negative gate.
    r"无(?=\s*(?:任何|多余|明显|文字|文本|字|水印|标志|标识|标注|标题|人物|人群|背景|"
    r"天空|云|阴影|反光|噪点|杂物|遮挡|边框|建筑|植被|广告|装饰|logo\b|text\b|sky\b))"
)
NEGATIVE_LABEL = (
    r"(?:\bnegative(?: prompt)?\b(?!\s+space\b)|"
    r"(?:负面|负向|反向)(?:提示词?|约束|描述|词|(?=\s*:)))"
)

# A scale bar or part diameter in millimeters is not a lens focal length.
MM_LENGTH = r"\b\d+(?:\.\d+)?\s*(?:mm\b|毫米)"
DIMENSION = (
    rf"(?:直径|半径|厚度|宽度|长度|尺寸|标尺|比例尺|scale bar|diameter)\s*(?:为|约|[=:])?\s*{MM_LENGTH}|"
    rf"{MM_LENGTH}\s*(?:直径|半径|厚度|宽度|长度|标尺|比例尺|scale bar|diameter)"
)


CATEGORY_PATTERNS = {
    "camera": [
        r"\bcamera\b",
        r"\blens\b",
        r"\b\d{2,3}\s*mm\b",
        r"\btelephoto\b",
        r"\b(?:wide|low|high)[- ]angle\b",
        r"\bmacro\b",
        r"\bdepth of field\b",
        r"\bfocus(?:ed|es|ing)?\b",
        r"\bshot\b",
        r"\bview\b",
        r"相机|镜头|机位|视角|焦距|景深|对焦|聚焦|光圈|广角|长焦|定焦|微距|特写|近景|远景|全景",
        r"仰拍|俯拍|平拍|航拍|仰视|俯视|平视|鸟瞰|俯瞰|[高低]角度|正交?投影|轴测|等距(?:视图|投影)",
        r"[正侧]视图|剖视|剖面图|平面图|背景虚化",
        r"\d{2,3}\s*毫米(?=拍摄|变焦)",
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
        r"构图|画框|前景|中景|后景|背景|居中|正中|中央|画面中心|对称|留白|负空间|三分[法线]|引导线|对角线|布局",
        r"[左右][侧边]|[上下][方部边]|[左右][上下]角|占据|占满|占画面|充满画面|填满画面",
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
        DIMENSION,
        r"尺度|比例尺|标尺|比例参照|尺寸标注|参照物|作为参照|大小对比|等比例|\b\d+\s*:\s*\d+\s*比例",
        r"人物|人影|人群|行人|旅人|探险者|战士|车辆|汽车|门窗|小人|微小|渺小|微缩|小型",
        r"[一二三四五六七八九十百\d]{1,4}分之[一二三四五六七八九十\d]{1,4}",
        r"(?:占(?:据|比)?|画面|高度|宽度)(?:画面)?(?:约|的|为)?\s*\d+(?:\.\d+)?\s*(?:%|/\s*\d+|成)",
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
        r"材质|材料|纹理|质感|表面|[哑亚]光|磨砂|拉丝|光泽|光滑|粗糙|半透明|湿润|潮湿|干燥|裂纹|龟裂|风化|锈蚀",
        r"金属|合金|不锈钢|矿物|岩石|石材|玻璃|塑料|陶瓷|木质|木纹|皮革|布料|织物|纤维|丝绸",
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
        r"环境|场景|背景|[白黑]底|沙漠|沙丘|沙尘|城市|街道|森林|山谷|海边|废墟|荒原|室内|室外|影棚|房间|实验室|试验台",
        r"天空|天际线|地平线|天气|风暴|暴雨|雨夜|雨天|雪地|黄昏|夜幕|薄雾|浓雾|迷雾|雾气|烟雾|烟尘|云层|云朵",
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
        r"光照|光线|光源|照明|灯光|布光|打光|阳光|日光|月光|自然光|柔光|硬光|逆光|背光|侧光|顶光|顺光|主光|补光",
        r"轮廓光|边缘光|体积光|漫射光|散射光|反射光|柔和的?光|光影|阴影|曝光|光晕|辉光|明暗",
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
        r"\bblack[- ]and[- ]white\b",
        r"颜色|色彩|配色|调色|色调|色系|色板|饱和度?|对比度|[冷暖]色|黑白|单色|[红橙黄绿青蓝紫灰金银]色",
        r"胶片|颗粒|写实|逼真|电影[感级风]|水彩|水墨|插画|概念图|概念艺术|矢量|线稿|线描",
    ],
    "negative_constraints": [NEGATIVE_LABEL, NEGATION],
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


# A negative block ends at the next positive header. Within ordinary prose,
# keep exclusions local, so "不要天空和云朵" differs from "不要天空，却有白云".
NEGATIVE_BLOCK = re.compile(
    rf"(?:{NEGATIVE_LABEL}\s*:|--no\b)(.*?)"
    r"(?=(?:\bpositive(?: prompt)?\b|正[向面](?:提示词?)?)\s*:|\Z)",
    FLAGS | re.DOTALL,
)
INLINE_EXCLUSION = re.compile(
    r"((?:天空|文字|文本)(?:不可见|不出现|不入镜|不显示)|"
    rf"(?:{NEGATION})"
    r'(?:(?!\b(?:but|with)\b|但是|但有|却|同时|写上|写着)[^,;.!?\n。！？"“「『‘])+)',
    FLAGS,
)


def split_prompt(text: str) -> tuple[str, str]:
    """Fold full-width punctuation and units, then separate labeled exclusions."""
    normalized = unicodedata.normalize("NFKC", text).replace("‐", "-").replace("–", "-")
    # Capturing split alternates ordinary text and the contents of negative blocks.
    parts = NEGATIVE_BLOCK.split(normalized)
    return ", ".join(parts[::2]), ", ".join(parts[1::2]).strip()


def has_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text, flags=FLAGS) for pattern in patterns)


def _find_contradictions(description: str, negative_block: str) -> list[str]:
    parts = INLINE_EXCLUSION.split(description)
    positive = ", ".join(parts[::2])
    negative = ", ".join([negative_block, *parts[1::2]])

    # The first term may be an exclusion. The second must always be requested.
    # Each bilingual pair has one stable label and incurs at most one penalty.
    rules = (
        (
            "wide-angle telephoto", positive,
            r"\bwide[- ]angle\b|广角",
            r"\btelephoto\b|长焦",
        ),
        (
            "shallow depth of field with everything sharp", positive,
            r"\bshallow depth of field\b|浅景深|景深浅",
            r"\beverything (?:in sharp focus|sharp)\b|全景深|深景深|"
            r"(?:全部|全画面|全景|全局|整个画面|所有(?:物体|元素|景物|细节|东西)|一切|前后景|"
            r"前景和背景|远近|从前景到背景|从近到远)(?:都|均|全部|都很)?(?:清晰|锐利)",
        ),
        (
            "no sky with clouds", negative,
            r"\bsky\b|天空",
            r"\bclouds?\b|云[层朵彩雾团海]|[白乌积浮彩朵片多]云(?!图)|云(?=$|[,。])",
        ),
        (
            "no text with quoted text", negative,
            r"(?<!extra )\btext\b|(?<!多余)(?<!其他)(?<!额外)(?:文字|文本|字样)|无字(?!幕)",
            r'"[^"\n]+"|“[^”\n]+”|「[^」\n]+」|『[^』\n]+』|‘[^’\n]+’',
        ),
        (
            "black and white with vibrant colors", positive,
            r"\bblack[- ]and[- ]white\b|黑白",
            r"\bvibrant colors?\b|(?:鲜艳的?|高饱和度?)(?:色彩|颜色|彩色)|(?:色彩|颜色)(?:非常)?鲜艳",
        ),
        (
            "minimalist with ultra detail", positive,
            r"\bminimalist\b|极简",
            r"\b(?:highly|ultra) detailed\b|超(?:高|多|丰富)?细节|细节(?:极其|极度|非常|高度|超)?丰富|"
            r"极其精细|超精细|高度细节化|细节繁复|极度详细",
        ),
    )
    return [
        label for label, source, left, right in rules
        if re.search(left, source, FLAGS) and re.search(right, positive, FLAGS)
    ]


def detect_contradictions(text: str) -> list[str]:
    return _find_contradictions(*split_prompt(text))


def lint_prompt(text: str, platform: str = "portable") -> dict:
    normalized_platform = platform.strip().lower()
    description, negative_block = split_prompt(text)
    present = []
    for category, patterns in CATEGORY_PATTERNS.items():
        source = description
        if category == "camera":
            source = re.sub(DIMENSION, " ", description, flags=FLAGS)
        if (category == "negative_constraints" and negative_block) or has_any(source, patterns):
            present.append(category)
    missing = [category for category in CATEGORY_PATTERNS if category not in present]
    contradictions = _find_contradictions(description, negative_block)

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
