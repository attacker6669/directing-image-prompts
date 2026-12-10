---
name: directing-image-prompts
description: Use when composing, revising, auditing, translating, or adapting English, Chinese, or mixed-language AI image-generation prompts, AI绘图提示词, 中英文绘图提示词检查, Midjourney, Stable Diffusion, SDXL, Flux, DALL-E, OpenAI image models, Leonardo, product photos, portraits, posters, thumbnails, reference-image edits, or image prompt quality checks.
---

# Directing Image Prompts

## Overview

Write image prompts as renderable visual specifications, not adjective piles. Preserve user intent, then translate abstract goals into camera, composition, scale, subject physics, environment, lighting, color, platform constraints, and useful negatives.

## Fast Workflow

1. Identify the mode: create, improve, audit, translate, adapt to platform, use reference image, or edit an existing image.
2. Load only the reference file needed from the table below.
3. Draft the prompt with the core visual stack.
4. If useful, run `scripts/prompt_lint.py` to catch missing controls and contradictions.
5. Return the prompt in the target platform format.

## Resource Map

| Need | Load |
| --- | --- |
| Platform-specific syntax or formatting | `references/platform-profiles.md` |
| Turn mood into camera/composition/light mechanisms | `references/visual-mechanisms.md` |
| Portrait, product, poster, architecture, thumbnail, or concept recipes | `references/purpose-recipes.md` |
| Negative prompts and absence rules | `references/negative-constraints.md` |
| Existing prompt review | `references/prompt-audit-rubric.md` |
| Rewrite examples | `references/examples.md` |
| Fillable prompt structures | `assets/templates/*.txt` |

## Core Visual Stack

Build or audit prompts in this order:

1. Visual thesis: what the viewer must immediately feel or understand.
2. Camera: camera height, angle, lens behavior, shot scale, focus target, depth of field.
3. Composition: frame placement, foreground/midground/background, subject proportions, negative space.
4. Scale: familiar anchors, measured ratios, or known objects.
5. Subject physics: identity, silhouette, anatomy/form, material, texture, surface, action, occlusion.
6. Environment: location, weather, atmosphere, horizon/sky/ground visibility, important absences.
7. Lighting: source direction, quality, scattering, bounce, rim light, exposure behavior.
8. Color and finish: palette, saturation, contrast, grain, medium, realism level.
9. Constraints: exact text, reference-image invariants, platform parameters, negative prompt.

## Scripts

### Prompt Lint

Use this to check whether a prompt has the minimum mechanical controls:

```bash
python scripts/prompt_lint.py --text "<prompt>" --platform portable
```

For Stable Diffusion, SDXL, or Flux:

```bash
python scripts/prompt_lint.py --text "<prompt>" --platform stable-diffusion
```

JSON output:

```bash
python scripts/prompt_lint.py --text "<prompt>" --platform portable --json
```

Check English, Simplified Chinese, or mixed prompts directly, without translating first. For example, audit this game concept prompt with a Chinese negative block.

```bash
python -X utf8 scripts/prompt_lint.py --text "游戏概念图，采用35mm俯拍，车辆居中占画面60%，磨砂金属，森林薄雾，侧逆光，冷色调。负面提示词：水印、乱码" --platform sdxl --json
```

The linter checks camera, composition, scale, material, environment, lighting, color/finish, negatives, and common contradictions. Treat `负面提示词：`, `反向提示词：`, `Negative:`, and `--no` as exclusions. Put them last or start the next positive block with `正向提示词：` or `Positive:`. Keep JSON keys and conflict labels in English. Explain missing controls and conflicts in the user's language. Verify each warning in context because the checks use keywords.

### Template Helper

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

## Platform Output Rule

- If no platform is specified, return a portable natural-language prompt plus optional `Negative:`.
- If Midjourney is specified, return a compact one-line prompt with concise `--no` terms and aspect ratio when useful.
- If Stable Diffusion, SDXL, or Flux is specified, return `Positive:` and `Negative:` blocks.
- If DALL-E or OpenAI image models are specified, return natural-language instructions with exact placement, text, and edit invariants.

## Reference Images And Edits

When a prompt uses an existing image, state roles explicitly:

- Reference image: borrow only the named style, identity, composition, color, or material.
- Edit target: preserve composition, lighting, identity, camera, and perspective unless the user asks to change them.
- Supporting image: use only for the named prop, texture, pose, outfit, or background.

For edits, repeat invariants every iteration: keep the same face, pose, crop, lighting direction, background perspective, and color palette; change only the requested element.

## Quality Gate

Before delivering, check:

- One visual priority dominates.
- Mood words are backed by visible mechanisms.
- Camera, composition, scale, material, environment, lighting, and color are controlled.
- User intent and named constraints are preserved.
- Platform formatting matches the target model.
- Negative constraints are specific and non-contradictory.
- Exact text is quoted and placed.

If a prompt fails the gate, revise it before output. For a deeper audit, load `references/prompt-audit-rubric.md`.

## Common Failure Pattern

Weak:

```text
A terrifying giant sandworm in the desert, cinematic, epic, ultra detailed.
```

Strong pattern:

```text
Photoreal cinematic desert scene, low-angle camera near human chest height, super-telephoto compression. A colossal circular sandworm mouth bursts from a dense ochre sandstorm and fills the upper four-fifths of the frame; five small desert warriors stand along the bottom edge as scale anchors. The mouth rim is matte, dry, mineral-like, eroded cracked strata; the rest of the body disappears into dust. Focus locks on the deep black radial interior. No sky, horizon, buildings, vegetation, or civilization. Hard sunlight from the upper right diffuses through airborne sand, with soft-edged shadows, weak rim light, low saturation, warm high-key contrast, fine film grain. Negative: no glossy skin, no cartoon style, no logo.
```

For more examples, load `references/examples.md`.
