# Analog meter reading: evaluation report

- Model: `ollama/qwen2.5vl:7b` (adapter: `ollama`)
- Prompt variant: `pointer_hint`
- Tolerance: ±2 units
- Dataset: 800 images, seed 42
- Run at: 2026-12-06T05:16:57+05:30

## Overall

- Accuracy: **38.8%** (310 / 800)
- Mean absolute error: 5.38
- Unparsed or failed replies: 0

## Accuracy by condition

| Condition | Correct | Accuracy | MAE | Unparsed |
|---|---|---|---|---|
| clean | 42 / 100 | 42.0% | 4.44 | 0 |
| glare | 42 / 100 | 42.0% | 4.44 | 0 |
| blur | 29 / 100 | 29.0% | 5.97 | 0 |
| rotation | 49 / 100 | 49.0% | 3.27 | 0 |
| perspective | 46 / 100 | 46.0% | 3.90 | 0 |
| low_light | 37 / 100 | 37.0% | 4.44 | 0 |
| low_contrast | 36 / 100 | 36.0% | 4.18 | 0 |
| counterweight | 29 / 100 | 29.0% | 12.43 | 0 |

## Worst failures

| Image | Condition | True | Predicted | Abs error | Raw reply |
|---|---|---|---|---|---|
| dial_0044_counterweight.png | counterweight | 11 | 65 | 54.00 | 65 |
| dial_0016_counterweight.png | counterweight | 2 | 55 | 53.00 | 55 |
| dial_0085_counterweight.png | counterweight | 3 | 55 | 52.00 | 55 |
| dial_0002_counterweight.png | counterweight | 4 | 55 | 51.00 | 55 |
| dial_0017_counterweight.png | counterweight | 15 | 65 | 50.00 | 65 |
| dial_0004_counterweight.png | counterweight | 10 | 55 | 45.00 | 55 |
| dial_0054_counterweight.png | counterweight | 99 | 55 | 44.00 | 55 |
| dial_0000_counterweight.png | counterweight | 19 | 62 | 43.00 | 62 |
| dial_0016_perspective.png | perspective | 2 | 45 | 43.00 | 45 |
| dial_0088_counterweight.png | counterweight | 98 | 55 | 43.00 | 55 |
| dial_0022_counterweight.png | counterweight | 13 | 55 | 42.00 | 55 |
| dial_0060_counterweight.png | counterweight | 97 | 55 | 42.00 | 55 |
| dial_0085_clean.png | clean | 3 | 45 | 42.00 | 45 |
| dial_0085_glare.png | glare | 3 | 45 | 42.00 | 45 |
| dial_0085_blur.png | blur | 3 | 45 | 42.00 | 45 |
