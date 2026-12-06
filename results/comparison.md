# Comparison of evaluation runs

Each row is one model with one prompt variant. Synthetic accuracy is within ±2 units on a
0–100 dial; real-photo accuracy is within ±2% (and ±5%) of each gauge's full scale.
Brackets give the 95% confidence interval (Wilson): two runs whose intervals overlap
heavily are not clearly different.

## Headline

| Run | Synthetic (all) | Synthetic: counterweight | Real ±2% | Real ±5% | Real: counterweight needles ±5% |
|---|---|---|---|---|---|
| `ollama_gemma3_4b` / `baseline` | 29.0% (26–32) | 27.0% (19–36) | 4.8% (2–12) | 7.1% (3–15) | 6.6% (3–16) |
| `ollama_gemma3_4b` / `pointer_hint` | 32.4% (29–36) | 28.0% (20–37) | 1.2% (0–6) | 3.6% (1–10) | 4.9% (2–13) |
| `ollama_qwen2.5vl_7b` / `baseline` | 59.0% (56–62) | 38.0% (29–48) | 13.1% (7–22) | 20.2% (13–30) | 14.8% (8–26) |
| `ollama_qwen2.5vl_7b` / `pointer_hint` | 38.8% (35–42) | 29.0% (21–39) | 9.5% (5–18) | 19.0% (12–29) | 14.8% (8–26) |

## Synthetic accuracy by condition

| Run | clean | glare | blur | rotation | perspective | low_light | low_contrast | counterweight |
|---|---|---|---|---|---|---|---|---|
| `ollama_gemma3_4b` / `baseline` | 31.0% | 31.0% | 22.0% | 30.0% | 30.0% | 28.0% | 33.0% | 27.0% |
| `ollama_gemma3_4b` / `pointer_hint` | 35.0% | 36.0% | 22.0% | 39.0% | 33.0% | 30.0% | 36.0% | 28.0% |
| `ollama_qwen2.5vl_7b` / `baseline` | 67.0% | 67.0% | 51.0% | 63.0% | 62.0% | 60.0% | 64.0% | 38.0% |
| `ollama_qwen2.5vl_7b` / `pointer_hint` | 42.0% | 42.0% | 29.0% | 49.0% | 46.0% | 37.0% | 36.0% | 29.0% |

## Real photos by group (within ±5% of scale)

| Run | type: pressure | type: aviation | tag: counterweight_needle | tag: dual_scale | tag: vintage | tag: second_pointer | tag: compound_scale | tag: at_rest | tag: occluded | tag: reversed_scale | tag: second_dial | tag: glare |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ollama_gemma3_4b` / `baseline` | 7.2% | 0.0% | 6.6% | 4.2% | 3.8% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| `ollama_gemma3_4b` / `pointer_hint` | 3.6% | 0.0% | 4.9% | 4.2% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| `ollama_qwen2.5vl_7b` / `baseline` | 20.5% | 0.0% | 14.8% | 20.8% | 23.1% | 0.0% | 25.0% | 0.0% | 66.7% | 0.0% | 0.0% | 0.0% |
| `ollama_qwen2.5vl_7b` / `pointer_hint` | 18.1% | 100.0% | 14.8% | 12.5% | 23.1% | 12.5% | 25.0% | 0.0% | 66.7% | 0.0% | 0.0% | 0.0% |
