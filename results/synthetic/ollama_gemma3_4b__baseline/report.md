# Analog meter reading: evaluation report

- Model: `ollama/gemma3:4b` (adapter: `ollama`)
- Prompt variant: `baseline`
- Tolerance: ±2 units
- Dataset: 800 images, seed 42
- Run at: 2026-12-06T05:45:05+05:30

## Overall

- Accuracy: **29.0%** (232 / 800)
- Mean absolute error: 15.18
- Unparsed or failed replies: 0

## Accuracy by condition

| Condition | Correct | Accuracy | MAE | Unparsed |
|---|---|---|---|---|
| clean | 31 / 100 | 31.0% | 14.24 | 0 |
| glare | 31 / 100 | 31.0% | 15.70 | 0 |
| blur | 22 / 100 | 22.0% | 18.10 | 0 |
| rotation | 30 / 100 | 30.0% | 12.23 | 0 |
| perspective | 30 / 100 | 30.0% | 13.57 | 0 |
| low_light | 28 / 100 | 28.0% | 14.34 | 0 |
| low_contrast | 33 / 100 | 33.0% | 13.61 | 0 |
| counterweight | 27 / 100 | 27.0% | 19.61 | 0 |

## Worst failures

| Image | Condition | True | Predicted | Abs error | Raw reply |
|---|---|---|---|---|---|
| dial_0016_perspective.png | perspective | 2 | 82 | 80.00 | 82 |
| dial_0016_blur.png | blur | 2 | 80 | 78.00 | 80 |
| dial_0009_rotation.png | rotation | 8 | 85 | 77.00 | 85 |
| dial_0085_glare.png | glare | 3 | 80 | 77.00 | 80 |
| dial_0085_blur.png | blur | 3 | 80 | 77.00 | 80 |
| dial_0009_blur.png | blur | 8 | 80 | 72.00 | 80 |
| dial_0002_clean.png | clean | 4 | 75 | 71.00 | 75 |
| dial_0002_glare.png | glare | 4 | 75 | 71.00 | 75 |
| dial_0002_rotation.png | rotation | 4 | 75 | 71.00 | 75 |
| dial_0004_low_light.png | low_light | 10 | 80 | 70.00 | 80 |
| dial_0004_counterweight.png | counterweight | 10 | 80 | 70.00 | 80 |
| dial_0044_counterweight.png | counterweight | 11 | 80 | 69.00 | 80 |
| dial_0085_low_light.png | low_light | 3 | 72 | 69.00 | 72 |
| dial_0002_blur.png | blur | 4 | 72 | 68.00 | 72 |
| dial_0022_counterweight.png | counterweight | 13 | 80 | 67.00 | 80 |
