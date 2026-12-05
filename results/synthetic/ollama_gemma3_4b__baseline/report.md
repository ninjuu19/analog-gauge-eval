# Analog meter reading: evaluation report

- Model: `ollama/gemma3:4b` (adapter: `ollama`)
- Prompt variant: `baseline`
- Tolerance: ±2 units
- Dataset: 240 images, seed 42
- Run at: 2026-12-06T03:16:57+05:30

## Overall

- Accuracy: **30.0%** (72 / 240)
- Mean absolute error: 19.23
- Unparsed or failed replies: 0

## Accuracy by condition

| Condition | Correct | Accuracy | MAE | Unparsed |
|---|---|---|---|---|
| clean | 10 / 30 | 33.3% | 17.07 | 0 |
| glare | 9 / 30 | 30.0% | 20.87 | 0 |
| blur | 11 / 30 | 36.7% | 21.37 | 0 |
| rotation | 9 / 30 | 30.0% | 15.70 | 0 |
| perspective | 8 / 30 | 26.7% | 16.87 | 0 |
| low_light | 7 / 30 | 23.3% | 20.90 | 0 |
| low_contrast | 10 / 30 | 33.3% | 15.37 | 0 |
| counterweight | 8 / 30 | 26.7% | 25.73 | 0 |

## Worst failures

| Image | Condition | True | Predicted | Abs error | Raw reply |
|---|---|---|---|---|---|
| dial_0016_perspective.png | perspective | 2 | 82 | 80.00 | 82 |
| dial_0016_blur.png | blur | 2 | 80 | 78.00 | 80 |
| dial_0009_rotation.png | rotation | 8 | 85 | 77.00 | 85 |
| dial_0009_blur.png | blur | 8 | 80 | 72.00 | 80 |
| dial_0002_clean.png | clean | 4 | 75 | 71.00 | 75 |
| dial_0002_glare.png | glare | 4 | 75 | 71.00 | 75 |
| dial_0002_rotation.png | rotation | 4 | 75 | 71.00 | 75 |
| dial_0004_low_light.png | low_light | 10 | 80 | 70.00 | 80 |
| dial_0004_counterweight.png | counterweight | 10 | 80 | 70.00 | 80 |
| dial_0002_blur.png | blur | 4 | 72 | 68.00 | 72 |
| dial_0022_counterweight.png | counterweight | 13 | 80 | 67.00 | 80 |
| dial_0009_glare.png | glare | 8 | 72 | 64.00 | 72 |
| dial_0000_glare.png | glare | 19 | 80 | 61.00 | 80 |
| dial_0000_blur.png | blur | 19 | 80 | 61.00 | 80 |
| dial_0000_counterweight.png | counterweight | 19 | 80 | 61.00 | 80 |
