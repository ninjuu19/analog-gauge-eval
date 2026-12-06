# Real gauge photos: evaluation report

- Model: `ollama/qwen2.5vl:7b`
- Prompt variant: `pointer_hint`
- Photos: 84 usable real photos from Wikimedia Commons (see `data/real/manifest.csv`)
- Tolerance: ±2% of full scale
- Run at: 2026-12-06T11:52:47+05:30

| Group | n | Correct (±2%) | Within ±5% | Median error (% of scale) | Unparsed |
|---|---|---|---|---|---|
| all | 84 | 9.5% | 19.0% | 48.3 | 0 |
| type: pressure | 83 | 9.6% | 18.1% | 48.3 | 0 |
| type: aviation | 1 | 0.0% | 100.0% | 4.0 | 0 |
| tag: counterweight_needle | 61 | 9.8% | 14.8% | 48.3 | 0 |
| tag: dual_scale | 24 | 8.3% | 12.5% | 63.7 | 0 |
| tag: vintage | 26 | 7.7% | 23.1% | 63.3 | 0 |
| tag: second_pointer | 8 | 0.0% | 12.5% | 41.7 | 0 |
| tag: compound_scale | 4 | 25.0% | 25.0% | 232.0 | 0 |
| tag: at_rest | 1 | 0.0% | 0.0% | 66.7 | 0 |
| tag: occluded | 3 | 66.7% | 66.7% | 1.5 | 0 |
| tag: reversed_scale | 1 | 0.0% | 0.0% | 45.0 | 0 |
| tag: second_dial | 1 | 0.0% | 0.0% | 41.7 | 0 |
| tag: glare | 2 | 0.0% | 0.0% | 80.0 | 0 |

## Worst failures

| Image | Type | Scale | True | Predicted | Error (% of scale) | Tags |
|---|---|---|---|---|---|---|
| real_f0e2fbdc56.jpg | pressure | 0–16 bar | 0 | 150 | 937.5 | counterweight_needle;dual_scale |
| real_4a08bac548.jpg | pressure | 0–7 kg/cm2 | 0 | 65 | 928.6 | counterweight_needle;dual_scale |
| real_a8cb2502cb.jpg | pressure | 0–5 atm | 0 | 45 | 900.0 | compound_scale;vintage |
| real_69f8fd7143.jpg | pressure | 0–4 kg/cm2 | 0 | 35 | 875.0 | counterweight_needle;dual_scale;occluded |
| real_953c96bf8f.jpg | pressure | 0–2500 bar | 0 | 10000 | 400.0 | counterweight_needle;dual_scale |
| real_3a23c503c1.jpg | pressure | 0–2500 bar | 900 | 10000 | 364.0 | counterweight_needle;dual_scale |
| real_2cdee87071.jpg | pressure | 0–60 MPa | 0 | 180 | 300.0 | counterweight_needle;dual_scale |
| real_e320f60bc0.jpg | pressure | 0–10 bar | 2.15 | 30 | 278.5 | counterweight_needle;dual_scale |
| real_35cfec1836.jpg | pressure | -1–9 bar | 1.8 | 25 | 232.0 | counterweight_needle;dual_scale;compound_scale |
| real_ea9bbd27e7.jpg | pressure | 0–100 bar | 0 | 130 | 130.0 | counterweight_needle;dual_scale |
| real_b188d24908.jpg | pressure | 0–30 psi | 0 | 24 | 80.0 | vintage |
| real_d61ea281e1.jpg | pressure | 0–35 kg/cm2 | 0 | 28 | 80.0 | counterweight_needle;vintage;glare |
| real_5a0433996f.jpg | pressure | 0–12 bar | 0 | 9 | 75.0 | counterweight_needle |
| real_c753772792.jpg | pressure | 0–3 kg/cm2 | 0 | 2.25 | 75.0 | counterweight_needle;vintage |
| real_149f01403d.jpg | pressure | 0–25 kg/cm2 | 0 | 18 | 72.0 | counterweight_needle;vintage |
| real_8b6a033c84.jpg | pressure | 0–200 psi | 0 | 140 | 70.0 | vintage |
| real_a2f361332f.jpg | pressure | 0–10 kg/cm2 | 0 | 7 | 70.0 | counterweight_needle |
| real_a73be7f4fe.jpg | pressure | 0–200 psi | 0 | 140 | 70.0 | vintage |
| real_af981953c5.jpg | pressure | 0–250 kPa | 0 | 175 | 70.0 | counterweight_needle |
| real_b2e5515025.jpg | pressure | 0–15 kg/cm2 | 0 | 10.5 | 70.0 | counterweight_needle;vintage |
