# Prompt Audit Rubric

Read this file when revising an existing prompt or checking whether a generated prompt is ready.

## Fast Audit

Score each category as 0 or 1:

| Category | Question |
| --- | --- |
| Intent | Is the visual thesis clear? |
| Camera | Are camera height, angle, lens, crop, or focus specified? |
| Composition | Are frame placement and foreground/background relationships controlled? |
| Scale | Is scale proven with a familiar anchor or measured ratio? |
| Subject | Is the subject physically specified rather than only named? |
| Material | Are surface and texture visible? |
| Environment | Is the world defined, including important absences? |
| Lighting | Is light direction and quality plausible? |
| Color | Are palette, contrast, saturation, or finish controlled? |
| Negatives | Are likely failures excluded without contradictions? |

8-10: ready or near-ready.
5-7: revise before use.
0-4: rebuild from structure.

## Script Check

Run:

```bash
python scripts/prompt_lint.py --text "<prompt>" --platform portable
```

For Stable Diffusion, SDXL, or Flux:

```bash
python scripts/prompt_lint.py --text "<prompt>" --platform stable-diffusion
```

The script checks mechanical completeness. It does not judge taste, originality, copyright risk, or whether a real generated image will be beautiful.

## Revision Order

1. Remove contradictions.
2. Restore user intent if enhancement drifted.
3. Add missing visual controls.
4. Add platform formatting.
5. Tighten negatives.
6. Remove filler tags.

## Red Flags

- Prompt only says "cinematic, epic, detailed."
- No camera or composition.
- No scale anchor for a huge subject.
- All subjects compete for focus.
- Atmosphere hides the primary subject by accident.
- Text is required but not quoted exactly.
- Product image hides the product.
- Platform-specific syntax is used for the wrong model.
