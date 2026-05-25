# Negative Constraints

Read this file when writing negative prompts, absence rules, or platform-specific exclusions.

## Rule

Use negatives to prevent likely failures. Do not paste a universal negative list unless the platform or user expects it.

## Core Categories

| Category | Use when | Examples |
| --- | --- | --- |
| Composition mistakes | Layout is fragile | cropped head, off-center product, blocked face |
| Extra objects | Model may add clutter | extra people, extra vehicles, unwanted buildings |
| Text and marks | Clean image needed | text, logo, watermark, signature |
| Style drift | Style must stay fixed | cartoon style, anime style, painterly finish |
| Material drift | Surface must be controlled | glossy skin, plastic texture, wet surface |
| Anatomy errors | People or hands visible | extra fingers, deformed hands, warped face |
| Product defects | Commercial product image | distorted label, melted geometry, misspelled text |
| Lighting errors | Realism matters | studio lighting, neon glow, fake volumetric beams |

## Portable Negative Block

```text
Negative: no text, logo, watermark, extra subjects, distorted anatomy, warped geometry, oversaturated color, cartoon style, low-quality blur.
```

Use this only as a starting point. Remove irrelevant terms.

## Stable Diffusion, SDXL, Flux

Use a separate negative prompt. Include:

- Defects: low quality, blurry, deformed, distorted.
- Unwanted additions: text, logo, watermark, extra people.
- Anatomy risks if people appear: extra fingers, malformed hands, asymmetrical eyes.
- Style exclusions: cartoon, anime, 3D render, if those styles are unwanted.

Do not add model-specific embeddings unless the user supplies them.

## Midjourney

Keep negatives short:

```text
--no text, logo, watermark, extra people
```

Midjourney often handles concise `--no` constraints better than long defect lists.

## OpenAI Image Models

Use natural-language absence rules:

```text
Do not include text, logos, watermarks, extra people, or visible brand marks.
```

For exact text, do not say "no text." Instead specify which text is allowed and where it goes.

## Contradiction Checks

Remove contradictions before output:

- "No sky" with clouds.
- "No text" with quoted display text.
- "Shallow depth of field" with "everything sharp."
- "Wide-angle telephoto."
- "Minimalist" with "ultra detailed everywhere."
