# Real gauge photos: evaluation report

- Model: `ollama/qwen2.5vl:7b`
- Prompt variant: `baseline`
- Photos: 40 usable real photos from Wikimedia Commons (see `data/real/manifest.csv`)
- Tolerance: ±2% of full scale
- Run at: 2026-12-06T02:21:36+05:30

| Group | n | Correct (±2%) | Within ±5% | Median error (% of scale) | Unparsed |
|---|---|---|---|---|---|
| all | 40 | 12.5% | 20.0% | 50.0 | 0 |
| type: pressure | 39 | 12.8% | 20.5% | 50.0 | 0 |
| type: aviation | 1 | 0.0% | 0.0% | 8.0 | 0 |
| tag: counterweight_needle | 32 | 15.6% | 18.8% | 55.0 | 0 |
| tag: dual_scale | 11 | 9.1% | 18.2% | 66.7 | 0 |
| tag: vintage | 11 | 0.0% | 9.1% | 57.1 | 0 |
| tag: at_rest | 1 | 0.0% | 0.0% | 66.7 | 0 |
| tag: occluded | 3 | 66.7% | 66.7% | 1.5 | 0 |
| tag: compound_scale | 2 | 0.0% | 0.0% | 100.0 | 0 |
| tag: second_pointer | 4 | 0.0% | 0.0% | 50.0 | 0 |
| tag: reversed_scale | 1 | 0.0% | 0.0% | 45.0 | 0 |
| tag: second_dial | 1 | 0.0% | 0.0% | 33.3 | 0 |
| tag: glare | 1 | 0.0% | 0.0% | 57.1 | 0 |

## Worst failures

| Image | Type | Scale | True | Predicted | Error (% of scale) | Tags |
|---|---|---|---|---|---|---|
| real_ea9bbd27e7.jpg | pressure | 0–100 bar | 0 | 1400 | 1400.0 | counterweight_needle;dual_scale |
| real_69f8fd7143.jpg | pressure | 0–4 kg/cm2 | 0 | 30 | 750.0 | counterweight_needle;dual_scale;occluded |
| real_a8cb2502cb.jpg | pressure | 0–5 atm | 0 | 5 | 100.0 | compound_scale;vintage |
| real_f0e2fbdc56.jpg | pressure | 0–16 bar | 0 | 15 | 93.8 | counterweight_needle;dual_scale |
| real_a2f361332f.jpg | pressure | 0–10 kg/cm2 | 0 | 9 | 90.0 | counterweight_needle |
| real_5a0433996f.jpg | pressure | 0–12 bar | 0 | 10 | 83.3 | counterweight_needle |
| real_c753772792.jpg | pressure | 0–3 kg/cm2 | 0 | 2.5 | 83.3 | counterweight_needle;vintage |
| real_de172ced94.jpg | pressure | 0–250 bar | 0 | 200 | 80.0 | counterweight_needle;dual_scale |
| real_00ec724ff8.jpg | pressure | 0–4 bar | 0.95 | 4 | 76.2 | counterweight_needle;dual_scale |
| real_149f01403d.jpg | pressure | 0–25 kg/cm2 | 0 | 18 | 72.0 | counterweight_needle;vintage |
| real_517eaef5f9.jpg | pressure | 0–300 mmHg | 0 | 200 | 66.7 | at_rest |
| real_a239bfb04d.jpg | pressure | 0–6 bar | 0 | 4 | 66.7 | counterweight_needle |
| real_b2e5515025.jpg | pressure | 0–15 kg/cm2 | 0 | 10 | 66.7 | counterweight_needle;vintage |
| real_ef44928a69.jpg | pressure | 0–15 psi | 0 | 10 | 66.7 | counterweight_needle;dual_scale |
| real_bf0ed34030.jpg | pressure | 0–300 pounds | 5 | 200 | 65.0 | counterweight_needle;vintage |
| real_09d84890d6.jpg | pressure | 0–6 bar | 1.25 | 5 | 62.5 | counterweight_needle |
| real_d61ea281e1.jpg | pressure | 0–35 kg/cm2 | 0 | 20 | 57.1 | counterweight_needle;vintage;glare |
| real_6aa848597f.jpg | pressure | 0–60 bar | 2 | 35 | 55.0 | counterweight_needle |
| real_ac856f8cb1.jpg | pressure | 0–6 bar | 0.85 | 4 | 52.5 | counterweight_needle;second_pointer |
| real_77c131a0c7.jpg | pressure | 0–1.6 MPa | 0 | 0.8 | 50.0 | counterweight_needle;second_pointer |
