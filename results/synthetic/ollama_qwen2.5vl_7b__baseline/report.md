# Analog meter reading: evaluation report

- Model: `ollama/qwen2.5vl:7b` (adapter: `ollama`)
- Prompt variant: `baseline`
- Tolerance: ±2 units
- Dataset: 800 images, seed 42
- Run at: 2026-12-06T04:33:59+05:30

## Overall

- Accuracy: **59.0%** (472 / 800)
- Mean absolute error: 4.61
- Unparsed or failed replies: 0

## Accuracy by condition

| Condition | Correct | Accuracy | MAE | Unparsed |
|---|---|---|---|---|
| clean | 67 / 100 | 67.0% | 2.84 | 0 |
| glare | 67 / 100 | 67.0% | 2.88 | 0 |
| blur | 51 / 100 | 51.0% | 4.87 | 0 |
| rotation | 63 / 100 | 63.0% | 2.18 | 0 |
| perspective | 62 / 100 | 62.0% | 2.93 | 0 |
| low_light | 60 / 100 | 60.0% | 3.03 | 0 |
| low_contrast | 64 / 100 | 64.0% | 2.78 | 0 |
| counterweight | 38 / 100 | 38.0% | 15.40 | 0 |

## Worst failures

| Image | Condition | True | Predicted | Abs error | Raw reply |
|---|---|---|---|---|---|
| dial_0011_counterweight.png | counterweight | 92 | 25 | 67.00 | 25 |
| dial_0054_counterweight.png | counterweight | 99 | 35 | 64.00 | 35 |
| dial_0012_counterweight.png | counterweight | 87 | 25 | 62.00 | 25 |
| dial_0024_counterweight.png | counterweight | 87 | 25 | 62.00 | 25 |
| dial_0092_counterweight.png | counterweight | 87 | 25 | 62.00 | 25 |
| dial_0099_counterweight.png | counterweight | 97 | 35 | 62.00 | 35 |
| dial_0032_counterweight.png | counterweight | 86 | 25 | 61.00 | 25 |
| dial_0088_counterweight.png | counterweight | 98 | 45 | 53.00 | 45 |
| dial_0039_counterweight.png | counterweight | 87 | 35 | 52.00 | 35 |
| dial_0085_counterweight.png | counterweight | 3 | 55 | 52.00 | 55 |
| dial_0096_counterweight.png | counterweight | 67 | 15 | 52.00 | 15 |
| dial_0052_counterweight.png | counterweight | 95 | 45 | 50.00 | 45 |
| dial_0060_counterweight.png | counterweight | 97 | 50 | 47.00 | 50 |
| dial_0029_blur.png | blur | 20 | 65 | 45.00 | 65 |
| dial_0044_counterweight.png | counterweight | 11 | 55 | 44.00 | 55 |
