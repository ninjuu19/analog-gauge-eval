# Real gauge photos: evaluation report

- Model: `ollama/qwen2.5vl:7b`
- Prompt variant: `baseline`
- Photos: 84 usable real photos from Wikimedia Commons (see `data/real/manifest.csv`)
- Tolerance: ±2% of full scale
- Run at: 2026-12-06T11:52:46+05:30

| Group | n | Correct (±2%) | Within ±5% | Median error (% of scale) | Unparsed |
|---|---|---|---|---|---|
| all | 84 | 13.1% | 20.2% | 45.0 | 0 |
| type: pressure | 83 | 13.3% | 20.5% | 45.0 | 0 |
| type: aviation | 1 | 0.0% | 0.0% | 8.0 | 0 |
| tag: counterweight_needle | 61 | 11.5% | 14.8% | 48.1 | 0 |
| tag: dual_scale | 24 | 16.7% | 20.8% | 66.7 | 0 |
| tag: vintage | 26 | 11.5% | 23.1% | 50.0 | 0 |
| tag: second_pointer | 8 | 0.0% | 0.0% | 33.3 | 0 |
| tag: compound_scale | 4 | 25.0% | 25.0% | 100.0 | 0 |
| tag: at_rest | 1 | 0.0% | 0.0% | 66.7 | 0 |
| tag: occluded | 3 | 66.7% | 66.7% | 1.5 | 0 |
| tag: reversed_scale | 1 | 0.0% | 0.0% | 45.0 | 0 |
| tag: second_dial | 1 | 0.0% | 0.0% | 33.3 | 0 |
| tag: glare | 2 | 0.0% | 0.0% | 62.5 | 0 |

## Worst failures

| Image | Type | Scale | True | Predicted | Error (% of scale) | Tags |
|---|---|---|---|---|---|---|
| real_ea9bbd27e7.jpg | pressure | 0–100 bar | 0 | 1400 | 1400.0 | counterweight_needle;dual_scale |
| real_953c96bf8f.jpg | pressure | 0–2500 bar | 0 | 20000 | 800.0 | counterweight_needle;dual_scale |
| real_69f8fd7143.jpg | pressure | 0–4 kg/cm2 | 0 | 30 | 750.0 | counterweight_needle;dual_scale;occluded |
| real_35cfec1836.jpg | pressure | -1–9 bar | 1.8 | 70 | 682.0 | counterweight_needle;dual_scale;compound_scale |
| real_3a23c503c1.jpg | pressure | 0–2500 bar | 900 | 10000 | 364.0 | counterweight_needle;dual_scale |
| real_e320f60bc0.jpg | pressure | 0–10 bar | 2.15 | 30 | 278.5 | counterweight_needle;dual_scale |
| real_2cdee87071.jpg | pressure | 0–60 MPa | 0 | 150 | 250.0 | counterweight_needle;dual_scale |
| real_a8cb2502cb.jpg | pressure | 0–5 atm | 0 | 5 | 100.0 | compound_scale;vintage |
| real_f0e2fbdc56.jpg | pressure | 0–16 bar | 0 | 15 | 93.8 | counterweight_needle;dual_scale |
| real_a2f361332f.jpg | pressure | 0–10 kg/cm2 | 0 | 9 | 90.0 | counterweight_needle |
| real_4a08bac548.jpg | pressure | 0–7 kg/cm2 | 0 | 6 | 85.7 | counterweight_needle;dual_scale |
| real_5a0433996f.jpg | pressure | 0–12 bar | 0 | 10 | 83.3 | counterweight_needle |
| real_c753772792.jpg | pressure | 0–3 kg/cm2 | 0 | 2.5 | 83.3 | counterweight_needle;vintage |
| real_de172ced94.jpg | pressure | 0–250 bar | 0 | 200 | 80.0 | counterweight_needle;dual_scale |
| real_00ec724ff8.jpg | pressure | 0–4 bar | 0.95 | 4 | 76.2 | counterweight_needle;dual_scale |
| real_b188d24908.jpg | pressure | 0–30 psi | 0 | 22 | 73.3 | vintage |
| real_149f01403d.jpg | pressure | 0–25 kg/cm2 | 0 | 18 | 72.0 | counterweight_needle;vintage |
| real_a73be7f4fe.jpg | pressure | 0–200 psi | 0 | 140 | 70.0 | vintage |
| real_dc67ee041a.jpg | pressure | 0–600 kPa | 0 | 420 | 70.0 | counterweight_needle |
| real_af981953c5.jpg | pressure | 0–250 kPa | 0 | 170 | 68.0 | counterweight_needle |
