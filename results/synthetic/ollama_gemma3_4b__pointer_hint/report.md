# Analog meter reading: evaluation report

- Model: `ollama/gemma3:4b` (adapter: `ollama`)
- Prompt variant: `pointer_hint`
- Tolerance: ±2 units
- Dataset: 240 images, seed 42
- Run at: 2026-12-06T03:30:23+05:30

## Overall

- Accuracy: **32.1%** (77 / 240)
- Mean absolute error: 17.75
- Unparsed or failed replies: 0

## Accuracy by condition

| Condition | Correct | Accuracy | MAE | Unparsed |
|---|---|---|---|---|
| clean | 9 / 30 | 30.0% | 17.90 | 0 |
| glare | 10 / 30 | 33.3% | 16.50 | 0 |
| blur | 10 / 30 | 33.3% | 20.20 | 0 |
| rotation | 15 / 30 | 50.0% | 15.63 | 0 |
| perspective | 7 / 30 | 23.3% | 14.47 | 0 |
| low_light | 8 / 30 | 26.7% | 18.73 | 0 |
| low_contrast | 12 / 30 | 40.0% | 12.17 | 0 |
| counterweight | 6 / 30 | 20.0% | 26.40 | 0 |

## Worst failures

| Image | Condition | True | Predicted | Abs error | Raw reply |
|---|---|---|---|---|---|
| dial_0002_glare.png | glare | 4 | 85 | 81.00 | 85 |
| dial_0016_perspective.png | perspective | 2 | 83 | 81.00 | 83 |
| dial_0016_blur.png | blur | 2 | 82 | 80.00 | 82 |
| dial_0002_clean.png | clean | 4 | 82 | 78.00 | 82 |
| dial_0009_blur.png | blur | 8 | 85 | 77.00 | 85 |
| dial_0009_rotation.png | rotation | 8 | 85 | 77.00 | 85 |
| dial_0009_counterweight.png | counterweight | 8 | 85 | 77.00 | 85 |
| dial_0004_counterweight.png | counterweight | 10 | 82 | 72.00 | 82 |
| dial_0002_rotation.png | rotation | 4 | 75 | 71.00 | 75 |
| dial_0022_counterweight.png | counterweight | 13 | 82 | 69.00 | 82 |
| dial_0002_blur.png | blur | 4 | 72 | 68.00 | 72 |
| dial_0016_rotation.png | rotation | 2 | 65 | 63.00 | 65 |
| dial_0000_glare.png | glare | 19 | 80 | 61.00 | 80 |
| dial_0000_counterweight.png | counterweight | 19 | 80 | 61.00 | 80 |
| dial_0002_low_contrast.png | low_contrast | 4 | 65 | 61.00 | 65 |
