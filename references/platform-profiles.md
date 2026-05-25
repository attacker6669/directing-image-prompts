# Platform Profiles

Read this file when the user names a target image model or asks for platform-specific prompt formatting.

## Portable Default

Use natural-language prompts when the platform is unknown. Keep the order stable:

1. Medium or realism level
2. Subject and action
3. Camera and composition
4. Environment
5. Lighting
6. Color and finish
7. Constraints and negatives

Return:

```text
Prompt: ...
Negative: ...
```

## Midjourney

Prefer concise, image-dense phrasing.

- Put subject, medium, style, camera, and mood early.
- Use `--ar` only when aspect ratio matters.
- Use stylization or chaos parameters only when the user asks for variation or strong style.
- Keep negative wording short: `--no text, logo, extra limbs`.
- Avoid long procedural instructions and numbered sections.

Example shape:

```text
[subject], [action], [camera/lens], [composition], [environment], [lighting], [color], [medium/style] --ar 16:9 --no text, logo
```

## Stable Diffusion, SDXL, Flux

Prefer separated positive and negative prompts.

- Positive prompt: subject first, then style, composition, lighting, material, environment, render quality.
- Negative prompt: defects, unwanted styles, extra objects, text/logos, anatomy errors, low-quality artifacts.
- Use weights, LoRA names, embeddings, ControlNet, or model-specific tokens only when the user provides them or explicitly asks.
- Do not invent model checkpoints or LoRA names.

Example shape:

```text
Positive: [subject], [composition], [camera], [material], [environment], [lighting], [style]
Negative: text, logo, watermark, extra fingers, deformed anatomy, low quality, blurry, oversaturated
```

## DALL-E And OpenAI Image Models

Prefer natural language with clear constraints.

- Explain exact placement, text, crop, and purpose.
- Use complete sentences rather than tag soup.
- Put readable text in quotes and specify where it appears.
- For edits, repeat invariants: keep identity, pose, crop, lighting direction, and perspective unless asked to change them.
- Avoid model flags such as `--ar` unless the interface explicitly supports them.

Example shape:

```text
Create a [medium/style] image of [subject]. The camera is [camera]. The composition places [layout]. Lighting comes from [direction]. Use [palette]. Do not include [negatives].
```

## Leonardo, Firefly, And General Web Generators

Use portable natural language plus short negatives.

- Mention commercial cleanliness, product visibility, and safe typography zones for marketing images.
- Avoid platform-specific syntax unless requested.
- When brand safety matters, specify no public logos or protected characters unless supplied by the user.

## Platform Choice Rule

If the user does not name a platform, write a portable prompt and optionally add:

```text
For Midjourney, compress this into one line and add aspect ratio parameters.
For Stable Diffusion or Flux, split it into Positive and Negative prompts.
```
