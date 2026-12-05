# Real gauge photos: evaluation report

- Model: `ollama/gemma3:4b`
- Prompt variant: `pointer_hint`
- Photos: 40 usable real photos from Wikimedia Commons (see `data/real/manifest.csv`)
- Tolerance: ±2% of full scale
- Run at: 2026-12-06T03:18:54+05:30

| Group | n | Correct (±2%) | Within ±5% | Median error (% of scale) | Unparsed |
|---|---|---|---|---|---|
| all | 40 | 2.5% | 7.5% | 62.5 | 0 |
| type: pressure | 39 | 2.6% | 7.7% | 62.5 | 0 |
| type: aviation | 1 | 0.0% | 0.0% | 20.0 | 0 |
| tag: counterweight_needle | 32 | 3.1% | 9.4% | 62.5 | 0 |
| tag: dual_scale | 11 | 0.0% | 9.1% | 60.0 | 0 |
| tag: vintage | 11 | 0.0% | 0.0% | 80.0 | 0 |
| tag: at_rest | 1 | 0.0% | 0.0% | 65.7 | 0 |
| tag: occluded | 3 | 0.0% | 0.0% | 31.0 | 0 |
| tag: compound_scale | 2 | 0.0% | 0.0% | 1000.0 | 0 |
| tag: second_pointer | 4 | 0.0% | 0.0% | 52.5 | 0 |
| tag: reversed_scale | 1 | 0.0% | 0.0% | 111.7 | 0 |
| tag: second_dial | 1 | 0.0% | 0.0% | 1000.0 | 0 |
| tag: glare | 1 | 0.0% | 0.0% | 85.7 | 0 |

## Worst failures

| Image | Type | Scale | True | Predicted | Error (% of scale) | Tags |
|---|---|---|---|---|---|---|
| real_00ec724ff8.jpg | pressure | 0–4 bar | 0.95 | 42 | 1026.2 | counterweight_needle;dual_scale |
| real_a8cb2502cb.jpg | pressure | 0–5 atm | 0 | 50 | 1000.0 | compound_scale;vintage |
| real_b76e78480b.jpg | pressure | 0–6 bar | 0 | 60 | 1000.0 | second_pointer;second_dial |
| real_418815a998.jpg | pressure | 0–6 bar | 0 | 31 | 516.7 | counterweight_needle;dual_scale |
| real_b4208248a6.jpg | pressure | 0–30 inches of mercury vacuum | 3.5 | -30 | 111.7 | reversed_scale;dual_scale |
| real_aed17f229b.jpg | pressure | 0–1.6 MPa | 0 | 1.6 | 100.0 | counterweight_needle |
| real_f0e2fbdc56.jpg | pressure | 0–16 bar | 0 | 15 | 93.8 | counterweight_needle;dual_scale |
| real_d61ea281e1.jpg | pressure | 0–35 kg/cm2 | 0 | 30 | 85.7 | counterweight_needle;vintage;glare |
| real_d851e18e4c.jpg | pressure | 0–250 kgf/cm2 | 0 | 210 | 84.0 | counterweight_needle;vintage |
| real_c753772792.jpg | pressure | 0–3 kg/cm2 | 0 | 2.5 | 83.3 | counterweight_needle;vintage |
| real_bf0ed34030.jpg | pressure | 0–300 pounds | 5 | 250 | 81.7 | counterweight_needle;vintage |
| real_149f01403d.jpg | pressure | 0–25 kg/cm2 | 0 | 20 | 80.0 | counterweight_needle;vintage |
| real_a239bfb04d.jpg | pressure | 0–6 bar | 0 | 4.6 | 76.7 | counterweight_needle |
| real_40a08ad1b8.jpg | pressure | 0–30 kg/cm2 | 2.4 | 25 | 75.3 | counterweight_needle;vintage |
| real_a2f361332f.jpg | pressure | 0–10 kg/cm2 | 0 | 7.5 | 75.0 | counterweight_needle |
| real_46146647f7.jpg | pressure | 0–7 kg/cm2 | 0 | 5 | 71.4 | counterweight_needle;dual_scale |
| real_5a0433996f.jpg | pressure | 0–12 bar | 0 | 8 | 66.7 | counterweight_needle |
| real_b2e5515025.jpg | pressure | 0–15 kg/cm2 | 0 | 10 | 66.7 | counterweight_needle;vintage |
| real_517eaef5f9.jpg | pressure | 0–300 mmHg | 0 | 197 | 65.7 | at_rest |
| real_09d84890d6.jpg | pressure | 0–6 bar | 1.25 | 5 | 62.5 | counterweight_needle |
