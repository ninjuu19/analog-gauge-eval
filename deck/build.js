// Builds deck/analog_gauge_eval_deck.pptx on the Innodata template backgrounds.
// Numbers come from deck/data.json (python deck/make_data.py).
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const Fa = require("react-icons/fa");

const D = JSON.parse(fs.readFileSync(path.join(__dirname, "data.json"), "utf8"));
const A = (f) => path.join(__dirname, "assets", f);
const TEAM_NAME = process.env.TEAM_NAME || "[Team name]";
const TEAM_LEAD = process.env.TEAM_LEAD || "[Team leader name]";
const REPO = "github.com/ninjuu19/analog-gauge-eval";

// Template palette: navy-to-orange gradient, near-black text.
const NAVY = "0E3A63", BLUE = "1F6FB2", SKY = "8DB4D9", ORANGE = "E07B2E", INK = "202729", MUTED = "5B6470";
const TINT = "EEF3F8", WARM = "FDF1E7", LINE = "D5DCE4", DARKCARD = "17324F", ICE = "C9D8E8";
const FONT = "Calibri";

const get = (m, v) => D.find((r) => r.model === m && r.variant === v);
const qb = get("Qwen2.5-VL 7B", "baseline"), qh = get("Qwen2.5-VL 7B", "pointer_hint");
const gb = get("Gemma 3 4B", "baseline");
const pct = (x, d = 0) => `${x.toFixed(d)}%`;

async function icon(Comp, color, px = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Comp, { color: "#" + color, size: px }));
  const buf = await sharp(Buffer.from(svg)).resize(px, px).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

async function main() {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in, same as the template
  pres.title = "Analog gauge reading: where vision models fail";
  pres.theme = { headFontFace: FONT, bodyFontFace: FONT };

  const ICONS = {};
  for (const [k, comp] of Object.entries({
    bullseye: Fa.FaBullseye, flask: Fa.FaFlask, star: Fa.FaStar, cogs: Fa.FaCogs, camera: Fa.FaCamera,
    plug: Fa.FaPlug, redo: Fa.FaRedoAlt, chart: Fa.FaChartBar, shield: Fa.FaShieldAlt, python: Fa.FaPython,
    image: Fa.FaImage, server: Fa.FaServer, cloud: Fa.FaCloud, vial: Fa.FaVial, docker: Fa.FaDocker,
    wiki: Fa.FaWikipediaW, robot: Fa.FaRobot, industry: Fa.FaIndustry, mobile: Fa.FaMobileAlt, check: Fa.FaClipboardCheck,
    ok: Fa.FaCheckCircle, flag: Fa.FaFlagCheckered, info: Fa.FaInfoCircle,
  })) ICONS[k] = await icon(comp, "FFFFFF");
  ICONS.okGreen = await icon(Fa.FaCheckCircle, "2E8B57");

  // ---------- helpers ----------
  function header(s, eyebrow, headline, dark) {
    s.addText(eyebrow.toUpperCase(), { x: 0.5, y: 0.74, w: 9, h: 0.24, fontSize: 10.5, bold: true, color: ORANGE, charSpacing: 2, margin: 0, isTextBox: true });
    s.addText(headline, { x: 0.5, y: 0.98, w: 9, h: 0.5, fontSize: 22, bold: true, color: dark ? "FFFFFF" : INK, margin: 0, valign: "top", isTextBox: true });
  }
  function slide(eyebrow, headline, dark) {
    const s = pres.addSlide();
    s.background = { path: A(dark ? "bg_dark.png" : "bg_02.png") };
    header(s, eyebrow, headline, dark);
    return s;
  }
  function card(s, x, y, w, h, fill) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || TINT }, line: { color: fill || TINT } });
  }
  function badge(s, key, x, y, d, color) {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: color || NAVY }, line: { color: color || NAVY } });
    const p = d * 0.25;
    s.addImage({ data: ICONS[key], x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p });
  }
  const chartText = { valAxisLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt" };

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
    const s = slide("Brief about the idea", "A misread gauge can hide a fault. Can AI read one?");
    s.addText([
      { text: "Plants, labs and ships still run on analog pressure gauges. Vision models are being proposed to read them from a camera, yet no benchmark checks whether they can.", options: { breakLine: true, paraSpaceAfter: 8 } },
      { text: "We built one: a generator of gauge dials with exact readings under controlled conditions, plus 84 hand-checked photos of real gauges. It queries a model, scores every answer and shows where it breaks.", options: {} },
    ], { x: 0.5, y: 1.68, w: 5.2, h: 2.0, fontSize: 13.5, color: INK, valign: "top", margin: 0, isTextBox: true });
    s.addText("WHO NEEDS IT", { x: 0.5, y: 3.78, w: 5, h: 0.22, fontSize: 10, bold: true, color: MUTED, charSpacing: 2, margin: 0, isTextBox: true });
    const users = [["robot", "Inspection robots and drones"], ["mobile", "Maintenance and safety apps"], ["check", "Teams choosing a model to deploy"]];
    users.forEach(([k, t], i) => {
      const y = 4.08 + i * 0.4;
      badge(s, k, 0.5, y, 0.3, i === 2 ? ORANGE : BLUE);
      s.addText(t, { x: 0.92, y, w: 4.6, h: 0.3, fontSize: 12.5, color: INK, margin: 0, valign: "middle", isTextBox: true });
    });
    const stats = [
      [pct(qb.syn.clean), `best open model on clean synthetic dials (${pct(qb.syn.all)} over all 8 conditions)`, NAVY, TINT],
      [pct(qb.real.acc2), "the same model on real gauge photos, within ±2% of scale", ORANGE, WARM],
      [`${qb.real.zero_ok} / ${qb.real.zeros}`, "real gauges resting on 0 that it read as 0", NAVY, TINT],
    ];
    stats.forEach(([big, small, c, f], i) => {
      const y = 1.68 + i * 1.22;
      card(s, 6.1, y, 3.4, 1.08, f);
      s.addText(big, { x: 6.3, y: y + 0.06, w: 3.0, h: 0.56, fontSize: 30, bold: true, color: c, margin: 0, isTextBox: true });
      s.addText(small, { x: 6.3, y: y + 0.6, w: 3.05, h: 0.44, fontSize: 10.5, color: MUTED, margin: 0, valign: "top", isTextBox: true });
    });
  }

  // 3. Opportunity
  {
    const s = slide("Opportunity", "A real industrial task that no benchmark measures");
    const cols = [
      ["bullseye", "How is it different?", ["Benchmarks test charts, documents and scenes, not instruments", "Synthetic dials give exact answers, one change at a time", "Real photos check the result holds in the field"]],
      ["flask", "How does it solve the problem?", ["Same dial, same reading, one condition changed", "Accuracy per condition isolates the cause", "84 real gauges confirm the failure is real"]],
      ["star", "USP", ["Found a specific, repeatable failure in current models", "A synthetic test reproduces it in minutes", "Pipeline proven by 23 planted-bug checks"]],
    ];
    cols.forEach(([k, h, pts], i) => {
      const x = 0.5 + i * 3.05, hot = i === 2;
      card(s, x, 1.68, 2.85, 3.6, hot ? WARM : TINT);
      badge(s, k, x + 0.22, 1.88, 0.5, hot ? ORANGE : NAVY);
      s.addText(h, { x: x + 0.22, y: 2.48, w: 2.45, h: 0.56, fontSize: 15, valign: "top", bold: true, color: INK, margin: 0, isTextBox: true });
      s.addText(pts.map((t, j) => ({ text: t, options: { bullet: { indent: 12 }, breakLine: j < pts.length - 1 } })),
        { x: x + 0.22, y: 3.1, w: 2.45, h: 2.1, fontSize: 12.5, color: INK, margin: 0, valign: "top", paraSpaceAfter: 9, isTextBox: true });
    });
  }

  // 4. Key finding (dark pattern break)
  {
    const s = slide("Key finding", "Vision models read the wrong end of the needle", true);
    const photos = [["real_02040d6620_sq.jpg", "Resting on 0", "Qwen 0.5 · Gemma 1.5"], ["real_1d4247c088_sq.jpg", "Reads 9 psi", "both models: 1.5 (bar scale)"]];
    photos.forEach(([f, h, t], i) => {
      const x = 0.5 + i * 2.55;
      s.addImage({ path: A(f), x, y: 1.7, w: 2.35, h: 2.35, altText: `${h}: ${t}` });
      s.addText(h, { x, y: 4.12, w: 2.35, h: 0.28, fontSize: 13, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
      s.addText(t, { x, y: 4.4, w: 2.35, h: 0.26, fontSize: 11.5, color: "F2A766", margin: 0, isTextBox: true });
    });
    s.addText("Photos: Amfeli, CC BY 4.0; Famartin, CC BY-SA 4.0 (Wikimedia Commons)", { x: 0.5, y: 4.78, w: 4.9, h: 0.2, fontSize: 8, color: ICE, margin: 0, isTextBox: true });
    const big = [
      [`${qb.real.zero_ok} / ${qb.real.zeros}`, "real gauges resting on 0 that the best open model read correctly. It names the value under the counterweight instead."],
      [`${pct(qb.syn.clean)} → ${pct(qb.syn.counterweight)}`, "same synthetic dial and reading, only the needle given a counterweight"],
    ];
    big.forEach(([b, t], i) => {
      const y = 1.7 + i * 1.6;
      card(s, 5.75, y, 3.75, 1.42, DARKCARD);
      s.addText(b, { x: 5.95, y: y + 0.1, w: 3.4, h: 0.62, fontSize: 32, bold: true, color: "FFFFFF", margin: 0, isTextBox: true });
      s.addText(t, { x: 5.95, y: y + 0.74, w: 3.4, h: 0.62, fontSize: 11, color: ICE, margin: 0, valign: "top", isTextBox: true });
    });
  }

  // 5. Features
  {
    const s = slide("Features offered by the solution", "Everything needed to test a vision model on gauges");
    const feats = [
      ["cogs", "Synthetic dial generator", "Seeded, exact readings: 100 dials x 8 conditions = 800 images, identical on any machine."],
      ["camera", "Real-photo test set", "363 Commons photos screened, 84 usable, every reading checked by a person."],
      ["plug", "Pluggable model adapters", "Ollama (local), Gemini, Claude and a mock. Keys only from environment variables."],
      ["redo", "Robust querying", "Retries, rate-limit waits, every raw reply logged, cached resume after any stop."],
      ["chart", "Scoring and reports", "Accuracy within tolerance, per-condition tables, worst failures, 95% intervals."],
      ["shield", "Validation built in", "55 unit tests and 23 planted bugs, all caught, on Windows and in Docker."],
    ];
    feats.forEach(([k, h, t], i) => {
      const c = i % 2, r = Math.floor(i / 2);
      const x = 0.5 + c * 4.6, y = 1.68 + r * 1.2;
      card(s, x, y, 4.4, 1.06);
      badge(s, k, x + 0.2, y + 0.24, 0.56, i === 5 ? ORANGE : NAVY);
      s.addText(h, { x: x + 0.95, y: y + 0.12, w: 3.3, h: 0.32, fontSize: 14, bold: true, color: INK, margin: 0, valign: "middle", isTextBox: true });
      s.addText(t, { x: x + 0.95, y: y + 0.46, w: 3.3, h: 0.55, fontSize: 11, color: MUTED, margin: 0, valign: "top", isTextBox: true });
    });
  }

  // 6. Process flow
  {
    const s = slide("Process flow", "Two test sets, one scoring pipeline");
    const steps = [["Generate", "Seeded dials, 8 conditions,\nexact true value"], ["Query", "Image + fixed prompt\nto each vision model"],
      ["Score", "±2 units (synthetic)\n±2% of span (real)"], ["Report", "Per-condition tables,\nworst failures, intervals"]];
    const w = 1.85, gap = 0.45, y = 1.8;
    steps.forEach(([h, t], i) => {
      const x = 0.5 + i * (w + gap), hot = i === 3;
      card(s, x, y, w, 1.3, hot ? WARM : TINT);
      s.addText(h, { x, y: y + 0.14, w, h: 0.38, align: "center", fontSize: 16, bold: true, color: hot ? ORANGE : NAVY, margin: 0, isTextBox: true });
      s.addText(t, { x: x + 0.1, y: y + 0.55, w: w - 0.2, h: 0.65, align: "center", fontSize: 11, color: INK, margin: 0, valign: "top", isTextBox: true });
      if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + w + 0.08, y: y + 0.47, w: gap - 0.16, h: 0.34, fill: { color: BLUE }, line: { color: BLUE } });
    });
    const y2 = 3.7;
    [["Commons photos", "363 downloaded,\n84 usable"], ["Hand labels", "reading, range, unit;\nall checked by a person"]].forEach(([h, t], i) => {
      const x = 0.5 + i * (w + gap);
      card(s, x, y2, w, 1.2);
      s.addText(h, { x, y: y2 + 0.12, w, h: 0.36, align: "center", fontSize: 15, bold: true, color: NAVY, margin: 0, isTextBox: true });
      s.addText(t, { x: x + 0.1, y: y2 + 0.5, w: w - 0.2, h: 0.62, align: "center", fontSize: 11, color: INK, margin: 0, valign: "top", isTextBox: true });
    });
    s.addShape(pres.shapes.RIGHT_ARROW, { x: 0.5 + w + 0.08, y: y2 + 0.43, w: gap - 0.16, h: 0.34, fill: { color: BLUE }, line: { color: BLUE } });
    s.addShape(pres.shapes.UP_ARROW, { x: 0.5 + (w + gap) + w / 2 - 0.17, y: 3.16, w: 0.34, h: 0.5, fill: { color: BLUE }, line: { color: BLUE } });
    card(s, 5.1, y2, 4.4, 1.2, WARM);
    badge(s, "chart", 5.3, y2 + 0.33, 0.54, ORANGE);
    s.addText("Both sets go through the same query, score and report steps. compare.py joins every model and prompt into one table.",
      { x: 6.05, y: y2 + 0.1, w: 3.3, h: 1.0, fontSize: 12, color: INK, margin: 0, valign: "middle", isTextBox: true });
  }

  // 7. What the pipeline produces
  {
    const s = slide("Sample outputs", "What the pipeline produces");
    const W = 1.85, Y = 1.66;
    const tiles = [
      ["dial_0003_clean.png", "Synthetic, clean", "true reading 19", NAVY],
      ["dial_0003_counterweight.png", "Synthetic, counterweight", "same dial, same 19", NAVY],
      ["real_02040d6620_sq.jpg", "Real: resting on 0", "Qwen 0.5 · Gemma 1.5", ORANGE],
      ["real_1d4247c088_sq.jpg", "Real: 9 psi", "both models: 1.5 (bar scale)", ORANGE],
    ];
    tiles.forEach(([f, h, t, c], i) => {
      const x = 0.5 + i * (W + 0.533);
      s.addImage({ path: A(f), x, y: Y, w: W, h: W, altText: `${h}: ${t}` });
      s.addText(h, { x, y: Y + W + 0.05, w: W + 0.3, h: 0.25, fontSize: 12, bold: true, color: c, margin: 0, isTextBox: true });
      s.addText(t, { x, y: Y + W + 0.3, w: W + 0.3, h: 0.22, fontSize: 10.5, color: INK, margin: 0, isTextBox: true });
    });
    s.addText("Photos: Amfeli, CC BY 4.0; Famartin, CC BY-SA 4.0 (Wikimedia Commons)", { x: 5.37, y: Y + W + 0.53, w: 4.13, h: 0.18, fontSize: 8, color: MUTED, margin: 0, isTextBox: true });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 4.32, w: 9.0, h: 0.98, rectRadius: 0.08, fill: { color: "1B1F24" }, line: { color: "1B1F24" } });
    const L = (t, c, last) => ({ text: t, options: { color: c, breakLine: !last } });
    s.addText([L("> python run_pipeline.py --adapter ollama", "8FC3FF"), L(`Overall accuracy (+/-2): ${pct(qb.syn.all, 1)} (472/800)`, "FFFFFF"),
      L("> python run_real.py --adapter ollama", "8FC3FF"), L(`Real photos: ${pct(qb.real.acc2, 1)} within ±2% of scale (11/84)`, "FFFFFF", true)],
      { x: 0.7, y: 4.38, w: 4.5, h: 0.86, fontFace: "Consolas", fontSize: 10, valign: "middle", margin: 0, isTextBox: true });
    s.addText([L("> python compare.py", "8FC3FF"), L("Wrote results/comparison.md", "FFFFFF"), L("> python validate.py", "8FC3FF"), L("Mutation score: 23/23", "F2A766", true)],
      { x: 5.37, y: 4.38, w: 4.0, h: 0.86, fontFace: "Consolas", fontSize: 10, valign: "middle", margin: 0, isTextBox: true });
  }

  // 8. Architecture
  {
    const s = slide("Architecture", "Four layers, each one swappable");
    const layers = [
      ["Run scripts", "run_pipeline.py  ·  run_real.py  ·  compare.py  ·  fetch_real_photos.py", NAVY, "FFFFFF"],
      ["Evaluation", "evaluate.py (retries, cache, raw log)  ·  scoring.py  ·  report.py", BLUE, "FFFFFF"],
      ["Model adapters", "models.py: Ollama (local)  ·  Gemini (OpenAI-compatible)  ·  Claude  ·  Mock", "3E7FB8", "FFFFFF"],
      ["Data", "dial.py · conditions.py · dataset.py (seeded)  ·  data/real/labels.csv", "DCE7F2", INK],
    ];
    layers.forEach(([h, t, fill, fc], i) => {
      const y = 1.68 + i * 0.8;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y, w: 6.6, h: 0.66, rectRadius: 0.06, fill: { color: fill }, line: { color: fill } });
      s.addText(h, { x: 0.72, y, w: 1.7, h: 0.66, fontSize: 13.5, bold: true, color: fc, margin: 0, valign: "middle", isTextBox: true });
      s.addText(t, { x: 2.4, y, w: 4.6, h: 0.66, fontSize: 10.5, color: fc, margin: 0, valign: "middle", isTextBox: true });
    });
    card(s, 7.35, 1.68, 2.15, 3.06, WARM);
    badge(s, "shield", 7.55, 1.86, 0.5, ORANGE);
    s.addText([
      { text: "Quality", options: { bold: true, fontSize: 14, color: ORANGE, breakLine: true } },
      { text: "55 unit tests", options: { breakLine: true } },
      { text: "23 planted bugs, all caught", options: { breakLine: true } },
      { text: "Docker: same results on Linux", options: { breakLine: true } },
      { text: "config.json: one seed for everything" },
    ], { x: 7.55, y: 2.48, w: 1.85, h: 2.2, fontSize: 11, color: INK, margin: 0, valign: "top", paraSpaceAfter: 6, isTextBox: true });
    s.addText("A new model is one adapter class; a new condition is one function.", { x: 0.5, y: 4.95, w: 9, h: 0.3, fontSize: 12, italic: true, color: MUTED, margin: 0, isTextBox: true });
  }

  // 9. Findings: models
  {
    const s = slide("Findings", "Every model drops sharply on real gauges");
    const models = [qb, gb], labels = models.map((m) => m.model);
    s.addChart(pres.charts.BAR, [
      { name: "Synthetic, clean", labels, values: models.map((m) => m.syn.clean) },
      { name: "Synthetic, counterweight", labels, values: models.map((m) => m.syn.counterweight) },
      { name: "Real photos (±2%)", labels, values: models.map((m) => +m.real.acc2.toFixed(1)) },
    ], {
      x: 0.4, y: 1.6, w: 5.9, h: 3.72, barDir: "col", barGapWidthPct: 60, chartColors: [BLUE, SKY, ORANGE],
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: INK, dataLabelFormatCode: '0"%"',
      valAxisMaxVal: 100, valAxisMinVal: 0, valAxisLabelFormatCode: '0"%"', valAxisLabelFontSize: 10, catAxisLabelFontSize: 11,
      valAxisLabelColor: MUTED, catAxisLabelColor: INK, valGridLine: { color: "E3E7EC", size: 0.5 }, catGridLine: { style: "none" },
      showLegend: true, legendPos: "b", legendFontSize: 10, legendColor: INK, ...chartText,
    });
    const notes = [
      ["Counterweight needle", `Same dial, same reading, only the needle shape changes: Qwen falls from ${pct(qb.syn.clean)} to ${pct(qb.syn.counterweight)}.`, ORANGE, WARM],
      ["Gauges at rest", `${qb.real.zeros} of 84 real gauges read 0. Qwen got ${qb.real.zero_ok}, Gemma ${gb.real.zero_ok}: both read the counterweight end.`, NAVY, TINT],
      ["Rounding", "All 800 of Qwen's synthetic answers are multiples of 5: it skips the minor ticks.", NAVY, TINT],
    ];
    notes.forEach(([h, t, c, f], i) => {
      const y = 1.68 + i * 1.22;
      card(s, 6.55, y, 2.95, 1.08, f);
      s.addText(h, { x: 6.72, y: y + 0.08, w: 2.65, h: 0.3, fontSize: 13, bold: true, color: c, margin: 0, isTextBox: true });
      s.addText(t, { x: 6.72, y: y + 0.4, w: 2.65, h: 0.64, fontSize: 10.5, color: INK, margin: 0, valign: "top", isTextBox: true });
    });
  }

  // 10. Findings: conditions and prompts
  {
    const s = slide("Findings", "What breaks the reading, and why a better prompt doesn't fix it");
    const conds = ["clean", "glare", "blur", "rotation", "perspective", "low_light", "low_contrast", "counterweight"];
    const nice = ["Clean", "Glare", "Blur", "Rotation", "Tilt", "Low light", "Low contrast", "Counterweight"];
    s.addChart(pres.charts.BAR, [
      { name: "Qwen2.5-VL 7B, baseline prompt", labels: nice, values: conds.map((c) => qb.syn[c]) },
      { name: "Same model, pointer_hint prompt", labels: nice, values: conds.map((c) => qh.syn[c]) },
    ], {
      x: 0.4, y: 1.6, w: 6.1, h: 3.72, barDir: "bar", barGapWidthPct: 45, chartColors: [BLUE, ORANGE],
      catAxisOrientation: "maxMin", valAxisHidden: true,
      showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 9, dataLabelColor: INK, dataLabelFormatCode: '0"%"',
      valAxisMaxVal: 100, valAxisMinVal: 0, catAxisLabelFontSize: 10.5, catAxisLabelColor: INK,
      valGridLine: { style: "none" }, catGridLine: { style: "none" },
      showLegend: true, legendPos: "b", legendFontSize: 10, legendColor: INK, ...chartText,
    });
    const notes = [
      ["Harmless", "Glare, tilt, rotation, low light and low contrast barely move accuracy.", NAVY, TINT],
      ["Harmful", `Blur (${pct(qb.syn.blur)}) and above all the counterweight needle (${pct(qb.syn.counterweight)}).`, NAVY, TINT],
      ["A prompt is not a fix", `Explaining the counterweight and asking to count ticks cut accuracy from ${pct(qb.syn.all)} to ${pct(qh.syn.all)}; the 95% ranges do not overlap.`, ORANGE, WARM],
    ];
    notes.forEach(([h, t, c, f], i) => {
      const y = 1.68 + i * 1.22;
      card(s, 6.75, y, 2.75, 1.08, f);
      s.addText(h, { x: 6.92, y: y + 0.08, w: 2.45, h: 0.3, fontSize: 13, bold: true, color: c, margin: 0, isTextBox: true });
      s.addText(t, { x: 6.92, y: y + 0.4, w: 2.45, h: 0.64, fontSize: 10.5, color: INK, margin: 0, valign: "top", isTextBox: true });
    });
  }

  // 11. Limitations and next steps (dark pattern break)
  {
    const s = slide("Limitations and next steps", "What the results don't show yet, and what comes next", true);
    const cols = [
      ["info", "Honest limits", BLUE, [
        "84 real photos: 95% ranges about ±7 points wide",
        "Two small open models (4B and 7B parameters)",
        "Labels by one annotator, checked by one person",
        "One synthetic dial design and scale range",
      ]],
      ["flag", "Roadmap to the finals", ORANGE, [
        "Large hosted models: Gemini adapter already built",
        "More gauge types, including our own photos",
        "Test a fix: locate the needle tip first, then read",
        "Package the counterweight test as a model screen",
      ]],
    ];
    cols.forEach(([k, h, c, pts], i) => {
      const x = 0.5 + i * 4.6;
      card(s, x, 1.68, 4.4, 3.6, DARKCARD);
      badge(s, k, x + 0.25, 1.88, 0.5, c);
      s.addText(h, { x: x + 0.9, y: 1.88, w: 3.3, h: 0.5, fontSize: 16, bold: true, color: "FFFFFF", margin: 0, valign: "middle", isTextBox: true });
      s.addText(pts.map((t, j) => ({ text: t, options: { bullet: { indent: 12 }, breakLine: j < pts.length - 1 } })),
        { x: x + 0.25, y: 2.65, w: 3.95, h: 2.5, fontSize: 14.5, color: "E6EDF5", margin: 0, valign: "top", paraSpaceAfter: 16, isTextBox: true });
    });
  }

  // 12. Technologies
  {
    const s = slide("Technologies used", "Built on free, open tooling");
    const tech = [
      ["python", "Python 3.13", "whole pipeline, standard-library HTTP"], ["image", "Pillow + NumPy", "dial rendering and image conditions"],
      ["server", "Ollama", "local Qwen2.5-VL 7B and Gemma 3 4B"], ["cloud", "Hosted-model adapters", "Gemini (OpenAI-compatible) and Claude"],
      ["vial", "unittest + mutation testing", "55 tests, 23 planted bugs"], ["docker", "Docker", "same build and results on Linux"],
      ["wiki", "Wikimedia Commons API", "real gauge photos with licences"], ["robot", "Claude Code", "coding agent used to build it (declared)"],
    ];
    tech.forEach(([k, h, t], i) => {
      const c = i % 2, r = Math.floor(i / 2), hot = i === 7;
      const x = 0.5 + c * 4.6, y = 1.68 + r * 0.9;
      card(s, x, y, 4.4, 0.78, hot ? WARM : TINT);
      badge(s, k, x + 0.17, y + 0.14, 0.5, hot ? ORANGE : NAVY);
      s.addText(h, { x: x + 0.85, y: y + 0.08, w: 3.45, h: 0.32, fontSize: 14, bold: true, color: hot ? ORANGE : NAVY, margin: 0, isTextBox: true });
      s.addText(t, { x: x + 0.85, y: y + 0.4, w: 3.45, h: 0.3, fontSize: 11, color: MUTED, margin: 0, isTextBox: true });
    });
  }

  // 13. Cost
  {
    const s = slide("Estimated implementation cost", "Runs end to end for $0");
    card(s, 0.5, 1.68, 3.3, 3.6, WARM);
    s.addText("$0", { x: 0.5, y: 2.0, w: 3.3, h: 1.4, align: "center", fontSize: 80, bold: true, color: ORANGE, margin: 0, isTextBox: true });
    s.addText("to run the whole benchmark", { x: 0.5, y: 3.45, w: 3.3, h: 0.4, align: "center", fontSize: 14, color: INK, margin: 0, isTextBox: true });
    const items = [
      ["server", "Open models run locally", "Ollama on a laptop GPU: about 1.5 to 2 hours per model for 800 images."],
      ["cloud", "No paid APIs needed", "Both models tested are open and free. Hosted-model adapters are ready but optional."],
      ["wiki", "Open-source tooling and data", "Python, Pillow, NumPy, Docker. Real photos are free-licensed from Wikimedia Commons."],
      ["redo", "Cheap to extend", "A new model is one adapter class; cached replies make reruns free."],
    ];
    items.forEach(([k, h, t], i) => {
      const y = 1.7 + i * 0.9;
      badge(s, k, 4.15, y + 0.04, 0.46, i === 0 ? ORANGE : NAVY);
      s.addText(h, { x: 4.8, y, w: 4.7, h: 0.32, fontSize: 14, bold: true, color: INK, margin: 0, isTextBox: true });
      s.addText(t, { x: 4.8, y: y + 0.33, w: 4.7, h: 0.48, fontSize: 11.5, color: MUTED, margin: 0, valign: "top", isTextBox: true });
    });
  }

  // 14. Deliverables
  {
    const s = slide("Hackathon requirements", "All five deliverables are in the repository");
    const rows = [
      ["Runnable source code", `Setup in README, one-command runs, Docker image.  ${REPO}`],
      ["Sample outputs", "results/: per-run reports, every raw model reply, comparison.md across models and prompts"],
      ["Validation evidence", "55 unit tests; 23 planted bugs all caught (Windows and Docker); fresh-clone test; manual fixes documented"],
      ["Technical explanation", "TECHNICAL.md: design decisions, assumptions, reused components, model choices, limitations, findings"],
      ["Walkthrough demo", "Video of the pipeline end to end: generate, query, score, compare, validate"],
    ];
    const head = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 12 } });
    const rowH = 0.6, tY = 1.68;
    s.addTable([[head(""), head("Deliverable"), head("Where it is")]].concat(rows.map(([a, b], i) => {
      const fill = { color: i % 2 ? "FFFFFF" : TINT };
      return [{ text: "", options: { fill } }, { text: a, options: { bold: true, color: INK, fill } }, { text: b, options: { color: INK, fill } }];
    })), { x: 0.5, y: tY, w: 9.0, colW: [0.5, 2.2, 6.3], fontSize: 11, fontFace: FONT, border: { type: "solid", pt: 0.5, color: LINE }, rowH: [0.42].concat(rows.map(() => rowH)), valign: "middle", margin: [0.03, 0.1, 0.03, 0.1] });
    rows.forEach((_, i) => s.addImage({ data: ICONS.okGreen, x: 0.62, y: tY + 0.42 + i * rowH + (rowH - 0.26) / 2, w: 0.26, h: 0.26 }));
  }

  // 15. Thank you
  pres.addSlide().background = { path: A("bg_11.png") };

  const out = path.join(__dirname, "analog_gauge_eval_deck.pptx");
  await pres.writeFile({ fileName: out });
  console.log("Wrote", out);
}

main().catch((e) => { console.error(e); process.exit(1); });
