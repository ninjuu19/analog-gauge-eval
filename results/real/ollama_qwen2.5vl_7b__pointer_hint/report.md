# Real gauge photos: evaluation report

- Model: `ollama/qwen2.5vl:7b`
- Prompt variant: `pointer_hint`
- Photos: 40 usable real photos from Wikimedia Commons (see `data/real/manifest.csv`)
- Tolerance: ±2% of full scale
- Run at: 2026-12-06T02:56:28+05:30

| Group | n | Correct (±2%) | Within ±5% | Median error (% of scale) | Unparsed |
|---|---|---|---|---|---|
| all | 40 | 12.5% | 22.5% | 45.0 | 0 |
| type: pressure | 39 | 12.8% | 20.5% | 45.0 | 0 |
| type: aviation | 1 | 0.0% | 100.0% | 4.0 | 0 |
| tag: counterweight_needle | 32 | 15.6% | 18.8% | 55.8 | 0 |
| tag: dual_scale | 11 | 9.1% | 18.2% | 63.7 | 0 |
| tag: vintage | 11 | 0.0% | 9.1% | 70.0 | 0 |
| tag: at_rest | 1 | 0.0% | 0.0% | 66.7 | 0 |
| tag: occluded | 3 | 66.7% | 66.7% | 1.5 | 0 |
| tag: compound_scale | 2 | 0.0% | 0.0% | 900.0 | 0 |
| tag: second_pointer | 4 | 0.0% | 0.0% | 41.7 | 0 |
| tag: reversed_scale | 1 | 0.0% | 0.0% | 45.0 | 0 |
| tag: second_dial | 1 | 0.0% | 0.0% | 41.7 | 0 |
| tag: glare | 1 | 0.0% | 0.0% | 80.0 | 0 |

## Worst failures

| Image | Type | Scale | True | Predicted | Error (% of scale) | Tags |
|---|---|---|---|---|---|---|
| real_f0e2fbdc56.jpg | pressure | 0–16 bar | 0 | 150 | 937.5 | counterweight_needle;dual_scale |
| real_a8cb2502cb.jpg | pressure | 0–5 atm | 0 | 45 | 900.0 | compound_scale;vintage |
| real_69f8fd7143.jpg | pressure | 0–4 kg/cm2 | 0 | 35 | 875.0 | counterweight_needle;dual_scale;occluded |
| real_ea9bbd27e7.jpg | pressure | 0–100 bar | 0 | 130 | 130.0 | counterweight_needle;dual_scale |
| real_d61ea281e1.jpg | pressure | 0–35 kg/cm2 | 0 | 28 | 80.0 | counterweight_needle;vintage;glare |
| real_5a0433996f.jpg | pressure | 0–12 bar | 0 | 9 | 75.0 | counterweight_needle |
| real_c753772792.jpg | pressure | 0–3 kg/cm2 | 0 | 2.25 | 75.0 | counterweight_needle;vintage |
| real_149f01403d.jpg | pressure | 0–25 kg/cm2 | 0 | 18 | 72.0 | counterweight_needle;vintage |
| real_a2f361332f.jpg | pressure | 0–10 kg/cm2 | 0 | 7 | 70.0 | counterweight_needle |
| real_b2e5515025.jpg | pressure | 0–15 kg/cm2 | 0 | 10.5 | 70.0 | counterweight_needle;vintage |
| real_d851e18e4c.jpg | pressure | 0–250 kgf/cm2 | 0 | 175 | 70.0 | counterweight_needle;vintage |
| real_de172ced94.jpg | pressure | 0–250 bar | 0 | 175 | 70.0 | counterweight_needle;dual_scale |
| real_517eaef5f9.jpg | pressure | 0–300 mmHg | 0 | 200 | 66.7 | at_rest |
| real_ef44928a69.jpg | pressure | 0–15 psi | 0 | 10 | 66.7 | counterweight_needle;dual_scale |
| real_09d84890d6.jpg | pressure | 0–6 bar | 1.25 | 5.2 | 65.8 | counterweight_needle |
| real_00ec724ff8.jpg | pressure | 0–4 bar | 0.95 | 3.5 | 63.7 | counterweight_needle;dual_scale |
| real_a239bfb04d.jpg | pressure | 0–6 bar | 0 | 3.5 | 58.3 | counterweight_needle |
| real_ac856f8cb1.jpg | pressure | 0–6 bar | 0.85 | 4.2 | 55.8 | counterweight_needle;second_pointer |
| real_bf0ed34030.jpg | pressure | 0–300 pounds | 5 | 150 | 48.3 | counterweight_needle;vintage |
| real_b4208248a6.jpg | pressure | 0–30 inches of mercury vacuum | 3.5 | -10 | 45.0 | reversed_scale;dual_scale |
