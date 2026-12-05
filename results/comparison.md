# Comparison of evaluation runs

Each row is one model with one prompt variant. Synthetic accuracy is within ±2 units on a
0–100 dial; real-photo accuracy is within ±2% (and ±5%) of each gauge's full scale.

## Headline

| Run | Synthetic (all) | Synthetic: counterweight | Real ±2% | Real ±5% | Real: counterweight needles ±5% |
|---|---|---|---|---|---|
| `ollama_qwen2.5vl_7b` / `baseline` | 65.8% | 50.0% | 12.5% | 20.0% | 18.8% |
| `ollama_qwen2.5vl_7b` / `pointer_hint` | 47.1% | 33.3% | 12.5% | 22.5% | 18.8% |

## Synthetic accuracy by condition

| Run | clean | glare | blur | rotation | perspective | low_light | low_contrast | counterweight |
|---|---|---|---|---|---|---|---|---|
| `ollama_qwen2.5vl_7b` / `baseline` | 73.3% | 73.3% | 50.0% | 66.7% | 70.0% | 70.0% | 73.3% | 50.0% |
| `ollama_qwen2.5vl_7b` / `pointer_hint` | 50.0% | 50.0% | 26.7% | 60.0% | 53.3% | 50.0% | 53.3% | 33.3% |

## Real photos by group (within ±5% of scale)

| Run | type: pressure | type: aviation | tag: counterweight_needle | tag: dual_scale | tag: vintage | tag: at_rest | tag: occluded | tag: compound_scale | tag: second_pointer | tag: reversed_scale | tag: second_dial | tag: glare |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ollama_qwen2.5vl_7b` / `baseline` | 20.5% | 0.0% | 18.8% | 18.2% | 9.1% | 0.0% | 66.7% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| `ollama_qwen2.5vl_7b` / `pointer_hint` | 20.5% | 100.0% | 18.8% | 18.2% | 9.1% | 0.0% | 66.7% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
