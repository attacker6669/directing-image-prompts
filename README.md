<p align="right">
  <a href="./README.md"><img alt="English" src="https://img.shields.io/badge/lang-English-blue.svg"></a>
  <a href="./README.zh-CN.md"><img alt="简体中文" src="https://img.shields.io/badge/lang-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-red.svg"></a>
</p>

# Image Prompt Director

`directing-image-prompts` is a Codex skill for writing, auditing, and adapting AI image-generation prompts with director-level visual control. It turns vague ideas like "cinematic," "terrifying," "premium," or "epic" into concrete camera, composition, scale, material, lighting, color, and platform constraints.

## Style Showcase

![Photoreal cinematic desert sandworm scene generated from a directed prompt](./assets/style-showcase-sandworm.png)

## Why This Skill Exists

Most weak image prompts fail because they stack adjectives instead of directing the image. This skill uses a visual-causality workflow:

```text
intent -> camera -> composition -> scale -> subject physics -> environment -> lighting -> color -> constraints
```

The goal is not longer prompts. The goal is prompts that image models can actually render with predictable visual priorities.

## What It Includes

- A concise Codex skill entry point in `SKILL.md`
- Platform guidance for Midjourney, Stable Diffusion, SDXL, Flux, DALL-E, OpenAI image models, Leonardo, and portable prompts
- Visual mechanism references for translating mood into renderable decisions
- Purpose recipes for portraits, products, posters, architecture/interiors, thumbnails, concept art, and cinematic scale scenes
- Negative prompt and absence-rule guidance
- A prompt audit rubric
- Reusable prompt templates
- A `prompt_lint.py` quality checker
- An `image_prompt.py` template helper
- Unit tests for the prompt linter

## Repository Structure

```text
directing-image-prompts/
  SKILL.md
  README.md
  README.zh-CN.md
  agents/
    openai.yaml
  assets/
    style-showcase-sandworm.png
    templates/
      architecture-interior.txt
      cinematic-scale.txt
      portrait.txt
      poster-cover.txt
      product.txt
      social-thumbnail.txt
  references/
    examples.md
    negative-constraints.md
    platform-profiles.md
    prompt-audit-rubric.md
    purpose-recipes.md
    visual-mechanisms.md
  scripts/
    image_prompt.py
    prompt_lint.py
  tests/
    test_prompt_lint.py
```

## Quick Start

Use the skill in Codex:

```text
Use $directing-image-prompts to turn this idea into a cinematic image prompt: a lone explorer facing a colossal machine buried in the desert.
```

Audit an existing prompt:

```text
Use $directing-image-prompts to audit and improve this prompt for Stable Diffusion: "a beautiful sci-fi city, epic, ultra detailed".
```

Adapt for a platform:

```text
Use $directing-image-prompts to rewrite this product image prompt for Midjourney.
```

## CLI Helpers

Run the prompt linter:

```bash
python scripts/prompt_lint.py --text "Photoreal product photo, 85mm lens, centered composition..." --platform portable
```

Audit an English, Simplified Chinese, or mixed prompt directly. Chinese and English terms can appear side by side, as in `采用35mm俯拍`. The report keeps the same English field names and conflict labels.

```bash
python -X utf8 scripts/prompt_lint.py --text "游戏概念图，采用35mm俯拍，车辆居中占画面60%，磨砂金属，森林薄雾，侧逆光，冷色调。负面提示词：水印、乱码" --platform sdxl --json
```

List exclusions last using `Negative:`, `负面提示词：`, or `--no`. An excluded term such as `telephoto` does not conflict with a requested wide-angle view or earn camera credit on its own.

Emit JSON:

```bash
python scripts/prompt_lint.py --text "<prompt>" --platform stable-diffusion --json
```

List bundled templates:

```bash
python scripts/image_prompt.py list-templates
```

Show a template:

```bash
python scripts/image_prompt.py show-template cinematic-scale
```

Create a scaffold:

```bash
python scripts/image_prompt.py scaffold --purpose product --brief "luxury perfume bottle" --platform openai
```

## Example

Weak prompt:

```text
A terrifying giant sandworm in the desert, cinematic, epic, ultra detailed.
```

Directed prompt:

```text
Photoreal cinematic desert scene, low-angle camera near human chest height, super-telephoto compression. A colossal circular sandworm mouth bursts from a dense ochre sandstorm and fills the upper four-fifths of the frame; five small desert warriors stand along the bottom edge as scale anchors. The mouth rim is matte, dry, mineral-like, eroded cracked strata; the rest of the body disappears into dust. Focus locks on the deep black radial interior. No sky, horizon, buildings, vegetation, or civilization. Hard sunlight from the upper right diffuses through airborne sand, with soft-edged shadows, weak rim light, low saturation, warm high-key contrast, fine film grain. Negative: no glossy skin, no cartoon style, no logo.
```

## Validation

Run tests:

```bash
python -X utf8 -m unittest discover -s tests -v
```

Validate the skill metadata with Codex's skill creator validator:

```bash
python -X utf8 path/to/quick_validate.py path/to/directing-image-prompts
```

The scripts use only Python standard library modules.

## Design Notes

This skill is intentionally not a random prompt tag generator. It is a director-style prompt system: it helps Codex choose visual mechanisms that create the intended viewer response. Use the reference files only when needed so the main `SKILL.md` stays compact.
