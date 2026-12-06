# Real gauge photos: evaluation report

- Model: `ollama/gemma3:4b`
- Prompt variant: `baseline`
- Photos: 84 usable real photos from Wikimedia Commons (see `data/real/manifest.csv`)
- Tolerance: ±2% of full scale
- Run at: 2026-12-06T11:53:46+05:30

| Group | n | Correct (±2%) | Within ±5% | Median error (% of scale) | Unparsed |
|---|---|---|---|---|---|
| all | 84 | 4.8% | 7.1% | 60.0 | 0 |
| type: pressure | 83 | 4.8% | 7.2% | 60.0 | 0 |
| type: aviation | 1 | 0.0% | 0.0% | 20.0 | 0 |
| tag: counterweight_needle | 61 | 6.6% | 6.6% | 62.5 | 0 |
| tag: dual_scale | 24 | 0.0% | 4.2% | 60.0 | 0 |
| tag: vintage | 26 | 3.8% | 3.8% | 64.8 | 0 |
| tag: second_pointer | 8 | 0.0% | 0.0% | 52.5 | 0 |
| tag: compound_scale | 4 | 0.0% | 0.0% | 37.5 | 0 |
| tag: at_rest | 1 | 0.0% | 0.0% | 65.7 | 0 |
| tag: occluded | 3 | 0.0% | 0.0% | 31.0 | 0 |
| tag: reversed_scale | 1 | 0.0% | 0.0% | 111.7 | 0 |
| tag: second_dial | 1 | 0.0% | 0.0% | 50.0 | 0 |
| tag: glare | 2 | 0.0% | 0.0% | 100.0 | 0 |

## Worst failures

| Image | Type | Scale | True | Predicted | Error (% of scale) | Tags |
|---|---|---|---|---|---|---|
| real_00ec724ff8.jpg | pressure | 0–4 bar | 0.95 | 45 | 1101.2 | counterweight_needle;dual_scale |
| real_3adb238ee3.jpg | pressure | 0–300 psi | 100 | 1800 | 566.7 | counterweight_needle;dual_scale |
| real_3a23c503c1.jpg | pressure | 0–2500 bar | 900 | 15000 | 564.0 | counterweight_needle;dual_scale |
| real_418815a998.jpg | pressure | 0–6 bar | 0 | 31 | 516.7 | counterweight_needle;dual_scale |
| real_a8cb2502cb.jpg | pressure | 0–5 atm | 0 | 25 | 500.0 | compound_scale;vintage |
| real_2cdee87071.jpg | pressure | 0–60 MPa | 0 | 210 | 350.0 | counterweight_needle;dual_scale |
| real_b4208248a6.jpg | pressure | 0–30 inches of mercury vacuum | 3.5 | -30 | 111.7 | reversed_scale;dual_scale |
| real_48d337b6e7.jpg | pressure | 0–1 bar | 0 | 1 | 100.0 | counterweight_needle;dual_scale |
| real_aed17f229b.jpg | pressure | 0–1.6 MPa | 0 | 1.6 | 100.0 | counterweight_needle |
| real_d61ea281e1.jpg | pressure | 0–35 kg/cm2 | 0 | 35 | 100.0 | counterweight_needle;vintage;glare |
| real_dcad22b01d.jpg | pressure | 0–1.6 MPa | 0 | 1.6 | 100.0 | counterweight_needle |
| real_f0e2fbdc56.jpg | pressure | 0–16 bar | 0 | 15 | 93.8 | counterweight_needle;dual_scale |
| real_a239bfb04d.jpg | pressure | 0–6 bar | 0 | 5.5 | 91.7 | counterweight_needle |
| real_8548651a2a.jpg | pressure | 0–600 bar | 0 | 534 | 89.0 | counterweight_needle |
| real_ec069b59d8.jpg | pressure | 0–10 bar | 0.3 | 9 | 87.0 |  |
| real_46146647f7.jpg | pressure | 0–7 kg/cm2 | 0 | 6 | 85.7 | counterweight_needle;dual_scale |
| real_dc67ee041a.jpg | pressure | 0–600 kPa | 0 | 510 | 85.0 | counterweight_needle |
| real_c753772792.jpg | pressure | 0–3 kg/cm2 | 0 | 2.5 | 83.3 | counterweight_needle;vintage |
| real_bf0ed34030.jpg | pressure | 0–300 pounds | 5 | 250 | 81.7 | counterweight_needle;vintage |
| real_149f01403d.jpg | pressure | 0–25 kg/cm2 | 0 | 20 | 80.0 | counterweight_needle;vintage |
