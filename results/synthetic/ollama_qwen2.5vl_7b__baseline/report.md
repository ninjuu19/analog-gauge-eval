# Analog meter reading: evaluation report

- Model: `ollama/qwen2.5vl:7b` (adapter: `ollama`)
- Prompt variant: `baseline`
- Tolerance: ±2 units
- Dataset: 240 images, seed 42
- Run at: 2026-12-06T02:29:17+05:30

## Overall

- Accuracy: **65.8%** (158 / 240)
- Mean absolute error: 4.55
- Unparsed or failed replies: 0

## Accuracy by condition

| Condition | Correct | Accuracy | MAE | Unparsed |
|---|---|---|---|---|
| clean | 22 / 30 | 73.3% | 2.37 | 0 |
| glare | 22 / 30 | 73.3% | 2.37 | 0 |
| blur | 15 / 30 | 50.0% | 6.57 | 0 |
| rotation | 20 / 30 | 66.7% | 2.10 | 0 |
| perspective | 21 / 30 | 70.0% | 2.73 | 0 |
| low_light | 21 / 30 | 70.0% | 2.47 | 0 |
| low_contrast | 22 / 30 | 73.3% | 2.37 | 0 |
| counterweight | 15 / 30 | 50.0% | 15.47 | 0 |

## Worst failures

| Image | Condition | True | Predicted | Abs error | Raw reply |
|---|---|---|---|---|---|
| dial_0011_counterweight.png | counterweight | 92 | 25 | 67.00 | 25 |
| dial_0012_counterweight.png | counterweight | 87 | 25 | 62.00 | 25 |
| dial_0024_counterweight.png | counterweight | 87 | 25 | 62.00 | 25 |
| dial_0029_blur.png | blur | 20 | 65 | 45.00 | 65 |
| dial_0022_counterweight.png | counterweight | 13 | 55 | 42.00 | 55 |
| dial_0000_counterweight.png | counterweight | 19 | 60 | 41.00 | 60 |
| dial_0017_counterweight.png | counterweight | 15 | 55 | 40.00 | 55 |
| dial_0007_counterweight.png | counterweight | 74 | 35 | 39.00 | 35 |
| dial_0004_blur.png | blur | 10 | 45 | 35.00 | 45 |
| dial_0016_counterweight.png | counterweight | 2 | 35 | 33.00 | 35 |
| dial_0002_counterweight.png | counterweight | 4 | 35 | 31.00 | 35 |
| dial_0016_perspective.png | perspective | 2 | 25 | 23.00 | 25 |
| dial_0002_blur.png | blur | 4 | 25 | 21.00 | 25 |
| dial_0016_clean.png | clean | 2 | 15 | 13.00 | 15 |
| dial_0016_glare.png | glare | 2 | 15 | 13.00 | 15 |
