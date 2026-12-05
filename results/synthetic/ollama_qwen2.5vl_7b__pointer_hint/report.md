# Analog meter reading: evaluation report

- Model: `ollama/qwen2.5vl:7b` (adapter: `ollama`)
- Prompt variant: `pointer_hint`
- Tolerance: ±2 units
- Dataset: 240 images, seed 42
- Run at: 2026-12-06T02:46:38+05:30

## Overall

- Accuracy: **47.1%** (113 / 240)
- Mean absolute error: 5.44
- Unparsed or failed replies: 0

## Accuracy by condition

| Condition | Correct | Accuracy | MAE | Unparsed |
|---|---|---|---|---|
| clean | 15 / 30 | 50.0% | 4.17 | 0 |
| glare | 15 / 30 | 50.0% | 3.93 | 0 |
| blur | 8 / 30 | 26.7% | 7.97 | 0 |
| rotation | 18 / 30 | 60.0% | 2.63 | 0 |
| perspective | 16 / 30 | 53.3% | 4.20 | 0 |
| low_light | 15 / 30 | 50.0% | 3.40 | 0 |
| low_contrast | 16 / 30 | 53.3% | 3.47 | 0 |
| counterweight | 10 / 30 | 33.3% | 13.77 | 0 |

## Worst failures

| Image | Condition | True | Predicted | Abs error | Raw reply |
|---|---|---|---|---|---|
| dial_0016_counterweight.png | counterweight | 2 | 55 | 53.00 | 55 |
| dial_0002_counterweight.png | counterweight | 4 | 55 | 51.00 | 55 |
| dial_0017_counterweight.png | counterweight | 15 | 65 | 50.00 | 65 |
| dial_0004_counterweight.png | counterweight | 10 | 55 | 45.00 | 55 |
| dial_0000_counterweight.png | counterweight | 19 | 62 | 43.00 | 62 |
| dial_0016_perspective.png | perspective | 2 | 45 | 43.00 | 45 |
| dial_0022_counterweight.png | counterweight | 13 | 55 | 42.00 | 55 |
| dial_0002_clean.png | clean | 4 | 45 | 41.00 | 45 |
| dial_0002_blur.png | blur | 4 | 45 | 41.00 | 45 |
| dial_0004_blur.png | blur | 10 | 45 | 35.00 | 45 |
| dial_0029_blur.png | blur | 20 | 55 | 35.00 | 55 |
| dial_0012_counterweight.png | counterweight | 87 | 55 | 32.00 | 55 |
| dial_0024_counterweight.png | counterweight | 87 | 55 | 32.00 | 55 |
| dial_0002_glare.png | glare | 4 | 35 | 31.00 | 35 |
| dial_0002_low_contrast.png | low_contrast | 4 | 25 | 21.00 | 25 |
