# Analog meter reading: evaluation report

- Model: `ollama/gemma3:4b` (adapter: `ollama`)
- Prompt variant: `pointer_hint`
- Tolerance: ±2 units
- Dataset: 800 images, seed 42
- Run at: 2026-12-06T06:13:11+05:30

## Overall

- Accuracy: **32.4%** (259 / 800)
- Mean absolute error: 15.00
- Unparsed or failed replies: 0

## Accuracy by condition

| Condition | Correct | Accuracy | MAE | Unparsed |
|---|---|---|---|---|
| clean | 35 / 100 | 35.0% | 15.00 | 0 |
| glare | 36 / 100 | 36.0% | 14.38 | 0 |
| blur | 22 / 100 | 22.0% | 16.78 | 0 |
| rotation | 39 / 100 | 39.0% | 12.28 | 0 |
| perspective | 33 / 100 | 33.0% | 13.01 | 0 |
| low_light | 30 / 100 | 30.0% | 14.26 | 0 |
| low_contrast | 36 / 100 | 36.0% | 13.44 | 0 |
| counterweight | 28 / 100 | 28.0% | 20.85 | 0 |

## Worst failures

| Image | Condition | True | Predicted | Abs error | Raw reply |
|---|---|---|---|---|---|
| dial_0085_clean.png | clean | 3 | 85 | 82.00 | 85 |
| dial_0002_glare.png | glare | 4 | 85 | 81.00 | 85 |
| dial_0016_perspective.png | perspective | 2 | 83 | 81.00 | 83 |
| dial_0016_blur.png | blur | 2 | 82 | 80.00 | 82 |
| dial_0085_glare.png | glare | 3 | 82 | 79.00 | 82 |
| dial_0085_blur.png | blur | 3 | 82 | 79.00 | 82 |
| dial_0002_clean.png | clean | 4 | 82 | 78.00 | 82 |
| dial_0009_blur.png | blur | 8 | 85 | 77.00 | 85 |
| dial_0009_rotation.png | rotation | 8 | 85 | 77.00 | 85 |
| dial_0009_counterweight.png | counterweight | 8 | 85 | 77.00 | 85 |
| dial_0004_counterweight.png | counterweight | 10 | 82 | 72.00 | 82 |
| dial_0002_rotation.png | rotation | 4 | 75 | 71.00 | 75 |
| dial_0044_counterweight.png | counterweight | 11 | 82 | 71.00 | 82 |
| dial_0022_counterweight.png | counterweight | 13 | 82 | 69.00 | 82 |
| dial_0077_counterweight.png | counterweight | 16 | 85 | 69.00 | 85 |
