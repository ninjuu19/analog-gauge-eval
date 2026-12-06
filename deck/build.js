// Builds deck/analog_gauge_eval_deck.pptx on the Innodata template backgrounds.
// Numbers come from deck/data.json (python deck/make_data.py).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const D = JSON.parse(fs.readFileSync(path.join(__dirname, "data.json"), "utf8"));
const A = (f) => path.join(__dirname, "assets", f);
const TEAM_NAME = process.env.TEAM_NAME || "[Team name]";
const TEAM_LEAD = process.env.TEAM_LEAD || "[Team leader name]";
const REPO = "github.com/ninjuu19/analog-gauge-eval";

// Template colours: navy-to-orange gradient, near-black text.
const NAVY = "0E3A63", BLUE = "1F6FB2", ORANGE = "E07B2E", INK = "202729", MUTED = "5B6470", TINT = "EEF3F8", WARM = "FDF1E7", LINE = "D5DCE4";
const HEAD = "Calibri", BODY = "Calibri";

const get = (m, v) => D.find((r) => r.model === m && r.variant === v);
const qb = get("Qwen2.5-VL 7B", "baseline"), qh = get("Qwen2.5-VL 7B", "pointer_hint");
const gb = get("Gemma 3 4B", "baseline"), gh = get("Gemma 3 4B", "pointer_hint");
const gem = get("Gemini 3.8 Flash", "baseline");
const hasGem = !!(gem && gem.real && gem.syn && gem.syn.clean !== undefined);
const pct = (x, d = 0) => `${x.toFixed(d)}%`;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in, same as the template
pres.title = "Analog gauge reading: where vision models fail";
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

function content(title) {
  const s = pres.addSlide();
  s.background = { path: A("bg_02.png") };
  s.addText(title, { x: 0.5, y: 0.78, w: 9, h: 0.5, fontFace: HEAD, fontSize: 24, bold: true, color: INK, margin: 0, isTextBox: true });
  return s;
}
function card(s, x, y, w, h, fill) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || TINT }, line: { color: fill || TINT } });
}
function numDot(s, n, x, y, color) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.36, h: 0.36, fill: { color: color || NAVY }, line: { color: color || NAVY } });
  s.addText(String(n), { x, y, w: 0.36, h: 0.36, align: "center", valign: "middle", fontSize: 13, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
}

// 1. Title
{
  const s = pres.addSlide();
  s.background = { path: A("bg_01.png") };
  const rows = [
    ["Team Name :", TEAM_NAME],
    ["Team Leader Name :", TEAM_LEAD],
    ["Problem Statement :", "Track 2, Visual Problem & Model Evaluation. Can vision models read an analog pressure gauge, and where do they fail?"],
  ];
  rows.forEach(([k, v], i) => {
    const y = 3.2 + i * 0.5;
    s.addText(k, { x: 0.35, y, w: 2.2, h: 0.4, fontSize: 16, bold: true, color: INK, margin: 0, valign: "top", isTextBox: true });
    s.addText(v, { x: 2.55, y, w: 7.0, h: i === 2 ? 0.8 : 0.4, fontSize: 16, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
}

// 2. Brief about the idea
{
  const s = content("Brief about the idea");
  s.addText([
    { text: "Factories, labs and plant rooms still run on analog gauges. Vision models are being pitched to read them from a photo, but nobody has checked how well they actually do it.", options: { breakLine: true, paraSpaceAfter: 8 } },
    { text: "We built an automated benchmark: a generator that draws gauge dials with an exact known reading under controlled conditions (blur, glare, tilt, low light, a counterweighted needle), plus 84 real gauge photos with hand-checked readings. It queries vision models, scores every answer and reports where they break.", options: { breakLine: true, paraSpaceAfter: 8 } },
    { text: "The main finding: models read the wrong end of the needle.", options: { bold: true, color: ORANGE } },
  ], { x: 0.5, y: 1.4, w: 5.2, h: 3.8, fontSize: 14, color: INK, valign: "top", margin: 0, isTextBox: true });

  const stats = [
    [pct(qb.syn.clean), "best open model, clean synthetic dials"],
    [pct(qb.real.acc2), "same model on real gauge photos (within ±2% of scale)"],
    [`${qb.real.zero_ok} / ${qb.real.zeros}`, "gauges resting at 0 that it read as 0"],
  ];
  stats.forEach(([big, small], i) => {
    const y = 1.35 + i * 1.3;
    card(s, 6.1, y, 3.4, 1.12, i === 1 ? WARM : TINT);
    s.addText(big, { x: 6.3, y: y + 0.08, w: 3.0, h: 0.6, fontSize: 32, bold: true, color: i === 1 ? ORANGE : NAVY, margin: 0, isTextBox: true });
    s.addText(small, { x: 6.3, y: y + 0.66, w: 3.0, h: 0.4, fontSize: 11, color: MUTED, margin: 0, valign: "top", isTextBox: true });
  });
}

// 3. Opportunity
{
  const s = content("Opportunity");
  const cols = [
    ["How is it different?", "Vision benchmarks test charts, documents and photos of everyday scenes. Reading an instrument is an industrial task nobody measures. We pair a controlled synthetic generator (exact answers, one change at a time) with real photos, to check that lab results hold in the field."],
    ["How does it solve the problem?", "The same dial at the same reading is drawn clean, blurred, tilted, with glare, or with a counterweighted needle. Accuracy per condition shows which factor causes errors. 84 real gauges confirm the failure is real, not an artefact of our drawings."],
    ["USP", "It found a specific, repeatable failure: models read the counterweight end of the needle. The synthetic counterweight test reproduces it in minutes, so any new model can be screened before it reads a real plant gauge. The pipeline is proven by 23 planted-bug checks."],
  ];
  cols.forEach(([h, t], i) => {
    const x = 0.5 + i * 3.05;
    card(s, x, 1.4, 2.85, 3.85, i === 2 ? WARM : TINT);
    numDot(s, i + 1, x + 0.2, 1.58, i === 2 ? ORANGE : NAVY);
    s.addText(h, { x: x + 0.66, y: 1.55, w: 2.1, h: 0.45, fontSize: 15, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
    s.addText(t, { x: x + 0.2, y: 2.15, w: 2.48, h: 3.0, fontSize: 14, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
}

// 4. Features
{
  const s = content("Features offered by the solution");
  const feats = [
    ["Synthetic dial generator", "Seeded, exact readings. 100 dials x 8 conditions = 800 test images, reproducible on any machine."],
    ["Real-photo test set", "363 gauge photos from Wikimedia Commons screened; 84 usable, every reading checked by a person."],
    ["Pluggable model adapters", "Local models via Ollama, Gemini via its API, Claude, and a mock for offline runs. Keys come from environment variables."],
    ["Robust querying", "Retries, rate-limit waits, every raw reply logged, and cached resume after any interruption."],
    ["Scoring and reports", "Accuracy within tolerance, per-condition tables, worst failures, 95% confidence intervals, one comparison table."],
    ["Validation built in", "55 unit tests and 23 planted bugs, all caught. Runs the same on Windows and in Docker."],
  ];
  feats.forEach(([h, t], i) => {
    const c = i % 2, r = Math.floor(i / 2);
    const x = 0.5 + c * 4.6, y = 1.4 + r * 1.3;
    card(s, x, y, 4.4, 1.15);
    numDot(s, i + 1, x + 0.18, y + 0.18, i === 5 ? ORANGE : NAVY);
    s.addText(h, { x: x + 0.66, y: y + 0.12, w: 3.6, h: 0.36, fontSize: 14, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
    s.addText(t, { x: x + 0.66, y: y + 0.5, w: 3.6, h: 0.6, fontSize: 11, color: MUTED, margin: 0, valign: "top", isTextBox: true });
  });
}

// 5. Process flow
{
  const s = content("Process flow");
  const steps = [
    ["Generate", "Seeded dials, 8 conditions,\nexact true value"],
    ["Query", "Image + fixed prompt\nto each vision model"],
    ["Score", "±2 units (synthetic)\n±2% of span (real)"],
    ["Report", "Per-condition tables,\nworst failures, CIs"],
  ];
  const w = 1.85, gap = 0.45, y = 1.65;
  steps.forEach(([h, t], i) => {
    const x = 0.5 + i * (w + gap);
    card(s, x, y, w, 1.35, i === 3 ? WARM : TINT);
    s.addText(h, { x, y: y + 0.12, w, h: 0.4, align: "center", fontSize: 16, bold: true, color: i === 3 ? ORANGE : NAVY, margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.1, y: y + 0.55, w: w - 0.2, h: 0.7, align: "center", fontSize: 11, color: INK, margin: 0, valign: "top", isTextBox: true });
    if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + w + 0.07, y: y + 0.5, w: gap - 0.14, h: 0.35, fill: { color: BLUE }, line: { color: BLUE } });
  });
  // real-photo lane
  const y2 = 3.55;
  const lane = [["Commons photos", "363 downloaded,\n84 usable"], ["Hand labels", "reading, range, unit;\nall checked by a person"]];
  lane.forEach(([h, t], i) => {
    const x = 0.5 + i * (w + gap);
    card(s, x, y2, w, 1.2);
    s.addText(h, { x, y: y2 + 0.1, w, h: 0.4, align: "center", fontSize: 15, bold: true, color: NAVY, margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.1, y: y2 + 0.5, w: w - 0.2, h: 0.6, align: "center", fontSize: 11, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
  s.addShape(pres.shapes.RIGHT_ARROW, { x: 0.5 + w + 0.07, y: y2 + 0.42, w: gap - 0.14, h: 0.35, fill: { color: BLUE }, line: { color: BLUE } });
  s.addShape(pres.shapes.UP_ARROW, { x: 0.5 + (w + gap) + w / 2 - 0.17, y: 3.08, w: 0.34, h: 0.42, fill: { color: BLUE }, line: { color: BLUE } });
  s.addText("Both sets go through the same query, score and report steps. compare.py joins every model and prompt into one table.", {
    x: 5.05, y: y2 + 0.05, w: 4.45, h: 1.1, fontSize: 12.5, color: INK, margin: 0, valign: "middle", isTextBox: true });
}

// 6. Mock-up: what the pipeline produces (synthetic pair + two real failures)
{
  const s = content("What the pipeline produces");
  const W = 1.95, Y = 1.3;
  const tiles = [
    ["dial_0003_clean.png", "Synthetic, clean", "true 19", NAVY],
    ["dial_0003_counterweight.png", "Synthetic, counterweight", "same dial, same 19", NAVY],
    ["real_02040d6620_sq.jpg", "Real: at rest on 0", "Qwen 0.5 · Gemma 1.5", ORANGE],
    ["real_1d4247c088_sq.jpg", "Real: 9 psi", "both models: 1.5 (bar scale)", ORANGE],
  ];
  tiles.forEach(([f, h, t, c], i) => {
    const x = 0.5 + i * (W + 0.4) - (i >= 2 ? 0 : 0);
    s.addImage({ path: A(f), x, y: Y, w: W, h: W, altText: `${h}: ${t}` });
    s.addText(h, { x, y: Y + W + 0.06, w: W, h: 0.26, fontSize: 12, bold: true, color: c, margin: 0, isTextBox: true });
    s.addText(t, { x, y: Y + W + 0.31, w: W, h: 0.24, fontSize: 10.5, color: INK, margin: 0, isTextBox: true });
  });
  s.addText("Photos: Amfeli, CC BY 4.0; Famartin, CC BY-SA 4.0 (Wikimedia Commons)", { x: 5.2, y: Y + W + 0.56, w: 4.3, h: 0.2, fontSize: 8, color: MUTED, margin: 0, isTextBox: true });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 4.2, w: 9.0, h: 1.1, rectRadius: 0.08, fill: { color: "1B1F24" }, line: { color: "1B1F24" } });
  const L = (t, c, last) => ({ text: t, options: { color: c, breakLine: !last } });
  s.addText([
    L("> python run_pipeline.py --adapter ollama", "8FC3FF"),
    L(`Overall accuracy (+/-2): ${pct(qb.syn.all, 1)} (472/800)`, "FFFFFF"),
    L("> python run_real.py --adapter ollama", "8FC3FF"),
    L(`Real photos: ${pct(qb.real.acc2, 1)} within ±2% of scale (11/84)`, "FFFFFF", true),
  ], { x: 0.7, y: 4.28, w: 4.5, h: 0.95, fontFace: "Consolas", fontSize: 10, valign: "middle", margin: 0, isTextBox: true });
  s.addText([
    L("> python compare.py", "8FC3FF"),
    L("Wrote results/comparison.md", "FFFFFF"),
    L("> python validate.py", "8FC3FF"),
    L("Mutation score: 23/23", "F2A766", true),
  ], { x: 5.3, y: 4.28, w: 4.0, h: 0.95, fontFace: "Consolas", fontSize: 10, valign: "middle", margin: 0, isTextBox: true });
}

// 7. Architecture
{
  const s = content("Architecture");
  const layers = [
    ["Run scripts", "run_pipeline.py  ·  run_real.py  ·  compare.py  ·  fetch_real_photos.py", NAVY, "FFFFFF"],
    ["Evaluation", "evaluate.py (retries, cache, raw log)  ·  scoring.py (tolerance, per condition)  ·  report.py", BLUE, "FFFFFF"],
    ["Model adapters", "models.py: Ollama (local)  ·  Gemini (OpenAI-compatible API)  ·  Claude  ·  Mock", "3E7FB8", "FFFFFF"],
    ["Data", "dial.py + conditions.py + dataset.py (synthetic, seeded)  ·  data/real/labels.csv (84 photos)", "DCE7F2", INK],
  ];
  layers.forEach(([h, t, fill, fc], i) => {
    const y = 1.38 + i * 0.86;
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y, w: 6.6, h: 0.72, rectRadius: 0.06, fill: { color: fill }, line: { color: fill } });
    s.addText(h, { x: 0.7, y, w: 1.7, h: 0.72, fontSize: 13.5, bold: true, color: fc, margin: 0, valign: "middle", isTextBox: true });
    s.addText(t, { x: 2.4, y, w: 4.6, h: 0.72, fontSize: 10.5, color: fc, margin: 0, valign: "middle", isTextBox: true });
  });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 7.35, y: 1.38, w: 2.15, h: 3.3, rectRadius: 0.08, fill: { color: WARM }, line: { color: WARM } });
  s.addText([
    { text: "Quality", options: { bold: true, fontSize: 14, color: ORANGE, breakLine: true } },
    { text: "tests/: 55 unit tests", options: { breakLine: true } },
    { text: "validate.py: 23 planted bugs", options: { breakLine: true } },
    { text: "Dockerfile: same results on Linux", options: { breakLine: true } },
    { text: "config.json: one seed, all settings" },
  ], { x: 7.5, y: 1.5, w: 1.9, h: 3.1, fontSize: 11, color: INK, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true });
  s.addText("Every layer is swappable: a new model is one adapter class; a new condition is one function.", { x: 0.5, y: 4.9, w: 9, h: 0.35, fontSize: 12, italic: true, color: MUTED, margin: 0, isTextBox: true });
}

// 8. Findings: models
{
  const s = content("Findings: every model drops on real gauges");
  const models = [qb, gb].concat(hasGem ? [gem] : []);
  const labels = models.map((m) => m.model);
  s.addChart(pres.charts.BAR, [
    { name: "Synthetic, clean", labels, values: models.map((m) => m.syn.clean) },
    { name: "Synthetic, counterweight", labels, values: models.map((m) => m.syn.counterweight) },
    { name: "Real photos (±2%)", labels, values: models.map((m) => +m.real.acc2.toFixed(1)) },
  ], {
    x: 0.4, y: 1.3, w: 5.9, h: 4.0, barDir: "col", barGapWidthPct: 60,
    chartColors: [BLUE, "8DB4D9", ORANGE],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: INK, dataLabelFormatCode: '0"%"',
    valAxisMaxVal: 100, valAxisMinVal: 0, valAxisLabelFormatCode: '0"%"', valAxisLabelFontSize: 10, catAxisLabelFontSize: 11,
    valAxisLabelColor: MUTED, catAxisLabelColor: INK, valGridLine: { color: "E3E7EC", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 10, legendColor: INK,
    valAxisLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt",
  });
  const notes = [
    ["Counterweight needle", `Same dial, same reading, only the needle shape changes: Qwen falls from ${pct(qb.syn.clean)} to ${pct(qb.syn.counterweight)}.`],
    ["Gauges at rest", `${qb.real.zeros} of 84 real gauges read 0. Qwen got ${qb.real.zero_ok}, Gemma ${gb.real.zero_ok}: they read the counterweight end.`],
    hasGem ? ["Large hosted model", `Gemini 3.8 Flash: ${pct(gem.syn.clean)} clean, ${pct(gem.syn.counterweight)} counterweight, ${pct(gem.real.acc2)} real, ${gem.real.zero_ok}/${gem.real.zeros} zero gauges right.`]
           : ["Rounding", "Every one of Qwen's 800 synthetic answers is a multiple of 5: it skips the minor ticks."],
  ];
  notes.forEach(([h, t], i) => {
    const y = 1.35 + i * 1.32;
    card(s, 6.55, y, 2.95, 1.18, i === 0 ? WARM : TINT);
    s.addText(h, { x: 6.7, y: y + 0.08, w: 2.7, h: 0.3, fontSize: 13, bold: true, color: i === 0 ? ORANGE : NAVY, margin: 0, isTextBox: true });
    s.addText(t, { x: 6.7, y: y + 0.4, w: 2.7, h: 0.74, fontSize: 10.5, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
}

// 9. Findings: conditions and prompts
{
  const s = content("Findings: what breaks the reading, and what doesn't fix it");
  const conds = ["clean", "glare", "blur", "rotation", "perspective", "low_light", "low_contrast", "counterweight"];
  const nice = ["Clean", "Glare", "Blur", "Rotation", "Tilt", "Low light", "Low contrast", "Counterweight"];
  s.addChart(pres.charts.BAR, [
    { name: "Qwen2.5-VL 7B, baseline prompt", labels: nice, values: conds.map((c) => qb.syn[c]) },
    { name: "Same model, pointer_hint prompt", labels: nice, values: conds.map((c) => qh.syn[c]) },
  ], {
    x: 0.4, y: 1.3, w: 6.1, h: 4.0, barDir: "bar", barGapWidthPct: 45,
    chartColors: [BLUE, ORANGE], catAxisOrientation: "maxMin", valAxisHidden: true,
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 9, dataLabelColor: INK, dataLabelFormatCode: '0"%"',
    valAxisMaxVal: 100, valAxisMinVal: 0, valAxisLabelFormatCode: '0"%"', valAxisLabelFontSize: 9, catAxisLabelFontSize: 10.5,
    valAxisLabelColor: MUTED, catAxisLabelColor: INK, valGridLine: { color: "E3E7EC", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 10, legendColor: INK,
    valAxisLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt",
  });
  const notes = [
    ["Harmless", "Glare, tilt, rotation, low light and low contrast barely move accuracy."],
    ["Harmful", `Blur (${pct(qb.syn.blur)}) and above all the counterweight needle (${pct(qb.syn.counterweight)}).`],
    ["A prompt is not a fix", `Explaining the counterweight and asking to count ticks cut accuracy from ${pct(qb.syn.all)} to ${pct(qh.syn.all)}; the 95% ranges do not overlap.`],
  ];
  notes.forEach(([h, t], i) => {
    const y = 1.35 + i * 1.32;
    card(s, 6.75, y, 2.75, 1.18, i === 2 ? WARM : TINT);
    s.addText(h, { x: 6.9, y: y + 0.08, w: 2.5, h: 0.3, fontSize: 13, bold: true, color: i === 2 ? ORANGE : NAVY, margin: 0, isTextBox: true });
    s.addText(t, { x: 6.9, y: y + 0.4, w: 2.5, h: 0.74, fontSize: 10.5, color: INK, margin: 0, valign: "top", isTextBox: true });
  });
}

// 10. Technologies
{
  const s = content("Technologies used");
  const tech = [
    ["Python 3.13", "whole pipeline, standard library HTTP"],
    ["Pillow + NumPy", "dial rendering and image conditions"],
    ["Ollama", "local Qwen2.5-VL 7B and Gemma 3 4B"],
    ["Hosted-model adapters", "Gemini (OpenAI-compatible) and Claude, keys from env vars"],
    ["unittest + mutation testing", "55 tests, 23 planted bugs"],
    ["Docker", "same build and results on Linux"],
    ["Wikimedia Commons API", "real gauge photos with licences"],
    ["Claude Code", "coding agent used to build it (declared)"],
  ];
  tech.forEach(([h, t], i) => {
    const c = i % 2, r = Math.floor(i / 2);
    const x = 0.5 + c * 4.6, y = 1.4 + r * 0.98;
    card(s, x, y, 4.4, 0.82, i === 7 ? WARM : TINT);
    s.addText(h, { x: x + 0.22, y: y + 0.08, w: 4.0, h: 0.34, fontSize: 14, bold: true, color: i === 7 ? ORANGE : NAVY, margin: 0, isTextBox: true });
    s.addText(t, { x: x + 0.22, y: y + 0.42, w: 4.0, h: 0.32, fontSize: 11, color: MUTED, margin: 0, isTextBox: true });
  });
}

// 11. Cost
{
  const s = content("Estimated implementation cost");
  card(s, 0.5, 1.4, 3.3, 3.85, WARM);
  s.addText("$0", { x: 0.5, y: 1.8, w: 3.3, h: 1.4, align: "center", fontSize: 80, bold: true, color: ORANGE, margin: 0, isTextBox: true });
  s.addText("to run the whole benchmark", { x: 0.5, y: 3.25, w: 3.3, h: 0.4, align: "center", fontSize: 14, color: INK, margin: 0, isTextBox: true });
  const items = [
    ["Open models run locally", "Ollama on a laptop GPU: about 1.5 to 2 hours per model for 800 images."],
    ["No paid APIs needed", "Both models tested are open and free. Adapters for hosted models (Gemini, Claude) are ready but optional."],
    ["Open-source tooling only", "Python, Pillow, NumPy, Docker. Real photos are free-licensed from Wikimedia Commons."],
    ["Cheap to extend", "A new model is one adapter class; cached replies mean reruns cost nothing."],
  ];
  items.forEach(([h, t], i) => {
    const y = 1.4 + i * 0.98;
    numDot(s, i + 1, 4.15, y + 0.06);
    s.addText(h, { x: 4.65, y, w: 4.85, h: 0.34, fontSize: 14, bold: true, color: INK, margin: 0, isTextBox: true });
    s.addText(t, { x: 4.65, y: y + 0.36, w: 4.85, h: 0.5, fontSize: 11.5, color: MUTED, margin: 0, valign: "top", isTextBox: true });
  });
}

// 12. Hackathon requirements
{
  const s = content("Hackathon deliverables");
  const rows = [
    ["Runnable source code", `Setup in README, one-command runs, Docker image.  ${REPO}`],
    ["Sample outputs", "results/: per-run reports, every raw model reply, comparison.md across models and prompts"],
    ["Validation evidence", "55 unit tests; 23 planted bugs all caught (Windows and Docker); fresh-clone test; manual fixes documented"],
    ["Technical explanation", "TECHNICAL.md: design decisions, assumptions, reused components, model choices, limitations, findings"],
    ["Walkthrough demo", "Video of the pipeline end to end: generate, query, score, compare, validate"],
  ];
  const head = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 12.5 } });
  s.addTable([[head("Deliverable"), head("Where it is")]].concat(rows.map(([a, b], i) => [
    { text: a, options: { bold: true, color: INK, fill: { color: i % 2 ? "FFFFFF" : TINT } } },
    { text: b, options: { color: INK, fill: { color: i % 2 ? "FFFFFF" : TINT } } },
  ])), { x: 0.5, y: 1.38, w: 9.0, colW: [2.4, 6.6], fontSize: 11.5, fontFace: BODY, border: { type: "solid", pt: 0.5, color: LINE }, rowH: 0.62, valign: "middle", margin: [0.04, 0.12, 0.04, 0.12] });
}

// 13. Thank you
{
  const s = pres.addSlide();
  s.background = { path: A("bg_11.png") };
}

pres.writeFile({ fileName: path.join(__dirname, "analog_gauge_eval_deck.pptx") }).then((f) => console.log("Wrote", f, hasGem ? "(with Gemini)" : "(without Gemini)"));
