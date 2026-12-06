// Builds deck/analog_gauge_eval_deck.pptx on the Innodata template backgrounds.
// Theme "Midnight Instrument": midnight panels with amber accents, like a backlit gauge.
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
const TEAM_NAME = process.env.TEAM_NAME || "Shura";
const TEAM_LEAD = process.env.TEAM_LEAD || "Bhavya Rawat";
const TEAM_MEMBERS = process.env.TEAM_MEMBERS || "Parth Vikram Singh, Tanmay Saxena";
const REPO = "github.com/ninjuu19/analog-gauge-eval";
const VIDEO = process.env.VIDEO_URL || "";  // demo video link, shown on slides 14 and 15 when set
const TOTAL = 15;

// Speaker notes: a short script per slide (about 30 to 45 seconds each)
const NOTES = [
  "We took Track 2: can a vision model read an analog pressure gauge, and where does it fail? Short answer: today's open models mostly can't, and we found one specific, repeatable reason why.",
  "Analog gauges are everywhere in plants, labs and ships, and vision models are being pitched to read them from a camera. Nobody measures whether they actually can. We built that measurement. The best open model scores 67% on clean synthetic dials but only 13% on real photos, and it read just 4 of 48 gauges sitting at zero correctly.",
  "Existing benchmarks test charts, documents and scenes, not instruments. Our approach pairs synthetic dials, where the exact answer is known and we change one thing at a time, with real photos that confirm the failure exists in the field. The result is a specific failure, not just a low score.",
  "This is the key finding. Real Bourdon gauges have a counterweight on the back of the needle. The models read that end. On the left, the gauge rests on zero and the models answer 0.5 and 1.5. On the right, the true reading is 9 psi and every model answers 1.5, from the wrong scale. Our synthetic test reproduces it: same dial, same value, add a counterweight and accuracy falls from 67% to 38%.",
  "Six parts make this a usable tool, not a one-off script: a seeded dial generator, a hand-checked real-photo set, pluggable adapters for local and hosted models, robust querying with logged replies and resume, scoring with confidence intervals, and validation built in.",
  "Two test sets go through one pipeline. Synthetic dials are generated with exact values; real photos come from Wikimedia Commons with hand labels. Both are queried with the same prompt, scored within a tolerance, and reported per condition. compare.py joins all runs into one table.",
  "Here is what a run actually produces. A clean synthetic dial and the same dial with a counterweight, then the two real photos with what the models said. Below is the real terminal output: 59% overall on synthetic, 13% on real photos, and the validation script catching all 26 planted bugs.",
  "The code is four layers: run scripts, evaluation, model adapters and data. Each can be swapped. Adding a model is one adapter class; adding a condition is one function. Everything is seeded from config.json, and Docker gives the same results on Linux.",
  "Across both models the pattern holds: clean synthetic is best, the counterweight costs a lot, and real photos are worst. Two more findings: zero-resting gauges are almost never read as zero, and every one of Qwen's 800 answers is a multiple of 5, so it ignores the minor ticks.",
  "Which conditions hurt? Glare, tilt, rotation and lighting barely matter. Blur and the counterweight do. We also tried the obvious fix, a prompt explaining the counterweight and asking the model to count ticks. It made things worse, from 59% to 39%, and the confidence intervals don't overlap. Prompting is not the fix.",
  "We are clear about the limits. 84 real photos give intervals about 7 points wide, we tested two small open models, and labels come from one annotator. For the finals we will run large hosted models with the adapter already built, add more gauge types, and test a fix that finds the needle tip before reading.",
  "Everything is free and open: Python, Pillow and NumPy, Ollama for local models, Docker, and the Wikimedia Commons API. We declare that Claude Code was used as a coding agent to build it.",
  "The whole benchmark runs for zero cost on a laptop GPU, about 1.5 to 2 hours per model for 800 images. No paid API is needed. Hosted models are optional and cached replies make reruns free.",
  "All five required deliverables are in the public repository: runnable code with Docker, sample outputs including every raw reply, validation evidence, the technical explanation and the walkthrough video.",
  "Thank you. Everything shown is in the public repository: the code, every raw model reply, the reports and the validation evidence. The numbers on these slides are generated from those files, so you can check any of them. Happy to take questions.",
];


// ---- palettes (pick with THEME=red|graphite|coral) ----
const THEMES = {
  // Editorial: white page, ink text, one "red zone" accent like the danger band on a gauge
  red: { bg: "bg_02.png", ACC: "C0392B", SEC: "9AA5B1", TER: "5B6875", TEXT: "1B1F24", SUB: "5F6B78", CARD: "F4F5F7", CARD_LINE: "E3E6EA",
    HOT: "FBEDEB", HOT_LINE: "E8B4AE", GREEN: "1F8A5B", ring: "FFFFFF", grid: "E6E9ED", list: "2B3138",
    layers: ["1B1F24", "333A43", "4D5560", "E9ECEF"], layerText: ["FFFFFF", "FFFFFF", "FFFFFF", "1B1F24"], layerLine: "D0D5DB",
    thead: "1B1F24", theadText: "FFFFFF", alt: "FFFFFF", photoFrame: "D9DDE2" },
  // Graphite: neutral charcoal (not navy), cool slate text, restrained teal accent
  graphite: { bg: "bg_graphite.png", ACC: "45B5A8", SEC: "8C96A3", TER: "4F5A66", TEXT: "EEF0F3", SUB: "A3ACB7", CARD: "1D2127", CARD_LINE: "2C323A",
    HOT: "17302D", HOT_LINE: "2F6D66", GREEN: "45B5A8", ring: "15181C", grid: "2A3038", list: "D5DAE0",
    layers: ["3A434E", "323A44", "2A313A", "22282F"], layerText: ["FFFFFF", "FFFFFF", "FFFFFF", "FFFFFF"], layerLine: "46505C",
    thead: "121417", theadText: "45B5A8", alt: "181B20", photoFrame: "2C323A" },
  // Ink & coral: white page, deep ink-blue headings, coral accent that echoes the template's orange
  coral: { bg: "bg_02.png", ACC: "E4572E", SEC: "7FA7CC", TER: "2F5D8A", TEXT: "0E2A47", SUB: "5A6B7D", CARD: "F3F6F9", CARD_LINE: "E1E7EE",
    HOT: "FDEEE9", HOT_LINE: "F3B9A6", GREEN: "1F8A5B", ring: "FFFFFF", grid: "E4E9EF", list: "22384F",
    layers: ["0E2A47", "1F4570", "2F5D8A", "E3EBF3"], layerText: ["FFFFFF", "FFFFFF", "FFFFFF", "0E2A47"], layerLine: "C9D6E3",
    thead: "0E2A47", theadText: "FFFFFF", alt: "FFFFFF", photoFrame: "D5DEE8" },
};
const TH = THEMES[process.env.THEME || "coral"];
const { ACC, SEC, TER, TEXT, SUB, CARD, CARD_LINE, HOT, HOT_LINE, GREEN } = TH;
const INK = "202729";        // only for the white title slide
const HEAD = "Georgia", BODY = "Segoe UI", SEMI = "Segoe UI Semibold", LIGHT = "Cambria";  // serif headlines; Cambria for big figures (Georgia's 0 is small); sans text
const OUTFILE = process.env.OUT || "analog_gauge_eval_deck.pptx";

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
  pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

  const names = {
    bullseye: Fa.FaBullseye, flask: Fa.FaFlask, star: Fa.FaStar, cogs: Fa.FaCogs, camera: Fa.FaCamera,
    plug: Fa.FaPlug, redo: Fa.FaRedoAlt, chart: Fa.FaChartBar, shield: Fa.FaShieldAlt, python: Fa.FaPython,
    image: Fa.FaImage, server: Fa.FaServer, cloud: Fa.FaCloud, vial: Fa.FaVial, docker: Fa.FaDocker,
    wiki: Fa.FaWikipediaW, robot: Fa.FaRobot, mobile: Fa.FaMobileAlt, check: Fa.FaClipboardCheck,
    flag: Fa.FaFlagCheckered, info: Fa.FaInfoCircle,
  };
  const IC = {}, ICD = {};
  for (const [k, c] of Object.entries(names)) { IC[k] = await icon(c, ACC); ICD[k] = await icon(c, "FFFFFF"); }
  const OK = await icon(Fa.FaCheckCircle, GREEN);

  // ---------- helpers ----------
  let num = 1;  // slide 1 is the template cover
  function slide(eyebrow, headline) {
    const s = pres.addSlide();
    num += 1;
    s.addNotes(NOTES[num - 1]);
    s.addText(`${String(num).padStart(2, "0")} / ${TOTAL}`, { x: 8.3, y: 0.76, w: 1.2, h: 0.22, fontFace: BODY, fontSize: 9, color: SUB, align: "right", charSpacing: 1, margin: 0, isTextBox: true });
    s.background = { path: A(TH.bg) };
    s.addText(eyebrow.toUpperCase(), { x: 0.5, y: 0.76, w: 7.6, h: 0.22, fontFace: BODY, fontSize: 9.5, bold: true, color: ACC, charSpacing: 3, margin: 0, isTextBox: true });
    s.addText(headline, { x: 0.5, y: 1.0, w: 9, h: 0.48, fontFace: HEAD, fontSize: 23, bold: false, color: TEXT, margin: 0, valign: "top", isTextBox: true });
    return s;
  }
  function card(s, x, y, w, h, hot) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.06, fill: { color: hot ? HOT : CARD }, line: { color: hot ? HOT_LINE : CARD_LINE, width: 0.75 } });
  }
  // icon in a ring: amber outline, amber glyph; "solid" for highlighted items
  function badge(s, key, x, y, d, solid) {
    s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: solid ? ACC : TH.ring }, line: { color: ACC, width: 1 } });
    const p = d * 0.27;
    s.addImage({ data: solid ? ICD[key] : IC[key], x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p });
  }
  const T = (s, text, o) => {
    const semi = o.bold && !o.fontFace;  // titles in semibold, which reads lighter than bold
    return s.addText(text, { fontFace: BODY, margin: 0, isTextBox: true, color: TEXT, ...o, ...(semi ? { fontFace: SEMI, bold: false } : {}) });
  };
  const chartBase = {
    showValue: true, dataLabelColor: TEXT, dataLabelFormatCode: '0"%"', valAxisMaxVal: 100, valAxisMinVal: 0,
    catAxisLabelColor: SUB, valAxisLabelColor: SUB, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: SUB,
    valAxisLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt",
    catAxisLineColor: CARD_LINE, valAxisLineShow: false,
  };

  // 1. Title (template, white area)
  {
    const s = pres.addSlide();
    s.background = { path: A("bg_01.png") };
    s.addNotes(NOTES[0]);
    const rows = [
      ["Team Name :", TEAM_NAME],
      ["Team Leader Name :", TEAM_LEAD],
      ["Team Members :", TEAM_MEMBERS],
      ["Problem Statement :", "Track 2, Visual Problem & Model Evaluation. Can vision models read an analog pressure gauge, and where do they fail?"],
    ];
    rows.forEach(([k, v], i) => {
      const y = 3.1 + i * 0.45;
      T(s, k, { x: 0.35, y, w: 2.2, h: 0.4, fontSize: 15, bold: true, color: INK, valign: "top" });
      T(s, v, { x: 2.55, y, w: 7.0, h: i === 3 ? 0.8 : 0.4, fontSize: 15, color: INK, valign: "top" });
    });
  }

  // 2. Brief about the idea
  {
    const s = slide("Brief about the idea", "A misread gauge can hide a fault. Can AI read one?");
    T(s, [
      { text: "Plants, labs and ships still run on analog pressure gauges. Vision models are being proposed to read them from a camera, yet no benchmark checks whether they can.", options: { breakLine: true, paraSpaceAfter: 9 } },
      { text: "We built one: a generator of gauge dials with exact readings under controlled conditions, plus 84 hand-checked photos of real gauges. It queries a model, scores every answer and shows where it breaks.", options: {} },
    ], { x: 0.5, y: 1.7, w: 5.2, h: 2.0, fontSize: 12.5, color: SUB, valign: "top", lineSpacingMultiple: 1.08 });
    T(s, "WHO NEEDS IT", { x: 0.5, y: 3.8, w: 5, h: 0.22, fontSize: 9, bold: true, color: ACC, charSpacing: 3 });
    [["robot", "Inspection robots and drones"], ["mobile", "Maintenance and safety apps"], ["check", "Teams choosing a model to deploy"]].forEach(([k, t], i) => {
      const y = 4.1 + i * 0.4;
      badge(s, k, 0.5, y, 0.3, false);
      T(s, t, { x: 0.92, y, w: 4.6, h: 0.3, fontSize: 12, valign: "middle" });
    });
    const stats = [
      [pct(qb.syn.clean), `best open model on clean synthetic dials (${pct(qb.syn.all)} over all 8 conditions)`, false],
      [pct(qb.real.acc2), "the same model on real gauge photos, within ±2% of scale", true],
      [`${qb.real.zero_ok} / ${qb.real.zeros}`, "real gauges resting on 0 that it read as 0", false],
    ];
    stats.forEach(([big, small, hot], i) => {
      const y = 1.7 + i * 1.2;
      card(s, 6.1, y, 3.4, 1.06, hot);
      T(s, big, { x: 6.3, y: y + 0.04, w: 3.0, h: 0.58, fontFace: LIGHT, fontSize: 32, color: hot ? ACC : TEXT });
      T(s, small, { x: 6.3, y: y + 0.6, w: 3.05, h: 0.42, fontSize: 10.5, color: SUB, valign: "top" });
    });
  }

  // 3. Opportunity
  {
    const s = slide("Opportunity", "A real industrial task that no benchmark measures");
    const cols = [
      ["bullseye", "How is it different?", ["Benchmarks test charts, documents and scenes, not instruments", "Synthetic dials give exact answers, one change at a time", "Real photos check the result holds in the field"]],
      ["flask", "How does it solve the problem?", ["Same dial, same reading, one condition changed", "Accuracy per condition isolates the cause", "84 real gauges confirm the failure is real"]],
      ["star", "USP", ["Found a specific, repeatable failure in current models", "A synthetic test reproduces it in minutes", "Pipeline proven by 26 planted-bug checks"]],
    ];
    cols.forEach(([k, h, pts], i) => {
      const x = 0.5 + i * 3.05, hot = i === 2;
      card(s, x, 1.7, 2.85, 3.58, hot);
      badge(s, k, x + 0.22, 1.9, 0.5, hot);
      T(s, h, { x: x + 0.22, y: 2.52, w: 2.45, h: 0.56, fontSize: 14, bold: true, color: hot ? ACC : TEXT, valign: "top" });
      T(s, pts.map((t, j) => ({ text: t, options: { bullet: { indent: 12 }, breakLine: j < pts.length - 1 } })),
        { x: x + 0.22, y: 3.12, w: 2.45, h: 2.05, fontSize: 12, color: SUB, valign: "top", paraSpaceAfter: 10 });
    });
  }

  // 4. Key finding
  {
    const s = slide("Key finding", "Vision models read the wrong end of the needle");
    [["real_02040d6620_sq.jpg", "Resting on 0", "Qwen 0.5 · Gemma 1.5"], ["real_1d4247c088_sq.jpg", "Reads 9 psi", "both models: 1.5 (bar scale)"]].forEach(([f, h, t], i) => {
      const x = 0.5 + i * 2.55;
      s.addShape(pres.shapes.RECTANGLE, { x: x - 0.03, y: 1.67, w: 2.41, h: 2.41, fill: { color: TH.photoFrame }, line: { color: TH.photoFrame } });
      s.addImage({ path: A(f), x, y: 1.7, w: 2.35, h: 2.35, altText: `${h}: ${t}` });
      T(s, h, { x, y: 4.14, w: 2.35, h: 0.28, fontSize: 12.5, bold: true });
      T(s, t, { x, y: 4.42, w: 2.35, h: 0.26, fontSize: 11, color: ACC });
    });
    T(s, "Photos: Amfeli, CC BY 4.0; Famartin, CC BY-SA 4.0 (Wikimedia Commons)", { x: 0.5, y: 4.8, w: 4.9, h: 0.2, fontSize: 7.5, color: SUB });
    [
      [`${qb.real.zero_ok} / ${qb.real.zeros}`, "real gauges resting on 0 that the best open model read correctly. It names the value under the counterweight instead.", true],
      [`${pct(qb.syn.clean)} → ${pct(qb.syn.counterweight)}`, "same synthetic dial and reading, only the needle given a counterweight", false],
    ].forEach(([b, t, hot], i) => {
      const y = 1.7 + i * 1.6;
      card(s, 5.75, y, 3.75, 1.42, hot);
      T(s, b, { x: 5.95, y: y + 0.08, w: 3.4, h: 0.64, fontFace: LIGHT, fontSize: 34, color: hot ? ACC : TEXT });
      T(s, t, { x: 5.95, y: y + 0.76, w: 3.4, h: 0.6, fontSize: 11, color: SUB, valign: "top" });
    });
  }

  // 5. Features
  {
    const s = slide("Features offered by the solution", "Everything needed to test a vision model on gauges");
    [
      ["cogs", "Synthetic dial generator", "Seeded, exact readings: 100 dials x 8 conditions = 800 images, identical on any machine."],
      ["camera", "Real-photo test set", "363 Commons photos screened, 84 usable, every reading checked by a person."],
      ["plug", "Pluggable model adapters", "Ollama (local), Gemini, Claude and a mock. Keys only from environment variables."],
      ["redo", "Robust querying", "Retries, rate-limit waits, every raw reply logged, cached resume after any stop."],
      ["chart", "Scoring and reports", "Accuracy within tolerance, per-condition tables, worst failures, 95% intervals."],
      ["shield", "Validation built in", "65 unit tests and 26 planted bugs, all caught; runs on Windows and in Docker."],
    ].forEach(([k, h, t], i) => {
      const c = i % 2, r = Math.floor(i / 2), hot = i === 5;
      const x = 0.5 + c * 4.6, y = 1.7 + r * 1.2;
      card(s, x, y, 4.4, 1.06, hot);
      badge(s, k, x + 0.2, y + 0.25, 0.56, hot);
      T(s, h, { x: x + 0.95, y: y + 0.13, w: 3.3, h: 0.32, fontSize: 13.5, bold: true, color: hot ? ACC : TEXT, valign: "middle" });
      T(s, t, { x: x + 0.95, y: y + 0.47, w: 3.3, h: 0.55, fontSize: 10.5, color: SUB, valign: "top" });
    });
  }

  // 6. Process flow
  {
    const s = slide("Process flow", "Two test sets, one scoring pipeline");
    const steps = [["Generate", "Seeded dials, 8 conditions,\nexact true value"], ["Query", "Image + fixed prompt\nto each vision model"],
      ["Score", "±2 units (synthetic)\n±2% of span (real)"], ["Report", "Per-condition tables,\nworst failures, intervals"]];
    const w = 1.85, gap = 0.45, y = 1.82;
    const arrow = (x, yy, kind) => s.addShape(kind || pres.shapes.RIGHT_ARROW, { x, y: yy, w: kind ? 0.32 : gap - 0.18, h: kind ? 0.46 : 0.3, fill: { color: ACC }, line: { color: ACC } });
    steps.forEach(([h, t], i) => {
      const x = 0.5 + i * (w + gap), hot = i === 3;
      card(s, x, y, w, 1.28, hot);
      T(s, `0${i + 1}`, { x: x + 0.15, y: y + 0.1, w: 0.5, h: 0.2, fontSize: 9, bold: true, color: ACC, charSpacing: 2 });
      T(s, h, { x, y: y + 0.28, w, h: 0.34, align: "center", fontSize: 15, bold: true, color: hot ? ACC : TEXT });
      T(s, t, { x: x + 0.1, y: y + 0.66, w: w - 0.2, h: 0.56, align: "center", fontSize: 10.5, color: SUB, valign: "top" });
      if (i < 3) arrow(x + w + 0.09, y + 0.49);
    });
    const y2 = 3.72;
    [["Commons photos", "363 downloaded,\n84 usable"], ["Hand labels", "reading, range, unit;\nall checked by a person"]].forEach(([h, t], i) => {
      const x = 0.5 + i * (w + gap);
      card(s, x, y2, w, 1.2);
      T(s, h, { x, y: y2 + 0.16, w, h: 0.34, align: "center", fontSize: 14, bold: true });
      T(s, t, { x: x + 0.1, y: y2 + 0.54, w: w - 0.2, h: 0.58, align: "center", fontSize: 10.5, color: SUB, valign: "top" });
    });
    arrow(0.5 + w + 0.09, y2 + 0.45);
    arrow(0.5 + (w + gap) + w / 2 - 0.16, 3.17, pres.shapes.UP_ARROW);
    card(s, 5.1, y2, 4.4, 1.2, true);
    badge(s, "chart", 5.3, y2 + 0.33, 0.54, true);
    T(s, "Both sets go through the same query, score and report steps. compare.py joins every model and prompt into one table.",
      { x: 6.05, y: y2 + 0.1, w: 3.3, h: 1.0, fontSize: 11.5, color: TEXT, valign: "middle" });
  }

  // 7. What the pipeline produces
  {
    const s = slide("Sample outputs", "What the pipeline produces");
    const W = 1.85, Y = 1.68;
    [
      ["dial_0003_clean.png", "Synthetic, clean", "true reading 19", false],
      ["dial_0003_counterweight.png", "Synthetic, counterweight", "same dial, same 19", false],
      ["real_02040d6620_sq.jpg", "Real: resting on 0", "Qwen 0.5 · Gemma 1.5", true],
      ["real_1d4247c088_sq.jpg", "Real: 9 psi", "both models: 1.5 (bar scale)", true],
    ].forEach(([f, h, t, real], i) => {
      const x = 0.5 + i * (W + 0.533);
      s.addShape(pres.shapes.RECTANGLE, { x: x - 0.03, y: Y - 0.03, w: W + 0.06, h: W + 0.06, fill: { color: TH.photoFrame }, line: { color: TH.photoFrame } });
      s.addImage({ path: A(f), x, y: Y, w: W, h: W, altText: `${h}: ${t}` });
      T(s, h, { x, y: Y + W + 0.07, w: W + 0.3, h: 0.25, fontSize: 11.5, bold: true, color: real ? ACC : TEXT });
      T(s, t, { x, y: Y + W + 0.32, w: W + 0.3, h: 0.22, fontSize: 10, color: SUB });
    });
    T(s, "Photos: Amfeli, CC BY 4.0; Famartin, CC BY-SA 4.0 (Wikimedia Commons)", { x: 5.37, y: Y + W + 0.55, w: 4.13, h: 0.18, fontSize: 7.5, color: SUB });
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 4.36, w: 9.0, h: 0.94, rectRadius: 0.06, fill: { color: "15191F" }, line: { color: "15191F", width: 0.75 } });
    const L = (t, c, last) => ({ text: t, options: { color: c, breakLine: !last } });
    T(s, [L("> python run_pipeline.py --adapter ollama", "8FBCE8"), L(`Overall accuracy (+/-2): ${pct(qb.syn.all, 1)} (472/800)`, "F4F7FB"),
      L("> python run_real.py --adapter ollama", "8FBCE8"), L(`Real photos: ${pct(qb.real.acc2, 1)} within ±2% of scale (11/84)`, "F4F7FB", true)],
      { x: 0.7, y: 4.4, w: 4.5, h: 0.86, fontFace: "Consolas", fontSize: 10, valign: "middle" });
    T(s, [L("> python compare.py", "8FBCE8"), L("Wrote results/comparison.md", "F4F7FB"), L("> python validate.py", "8FBCE8"), L("Mutation score: 26/26", "F2B07A", true)],
      { x: 5.37, y: 4.4, w: 4.0, h: 0.86, fontFace: "Consolas", fontSize: 10, valign: "middle" });
  }

  // 8. Architecture
  {
    const s = slide("Architecture", "Four layers, each one swappable");
    [
      ["Run scripts", "run_pipeline.py  ·  run_real.py  ·  compare.py  ·  fetch_real_photos.py", 0],
      ["Evaluation", "evaluate.py (retries, cache, raw log)  ·  scoring.py  ·  report.py", 1],
      ["Model adapters", "models.py: Ollama (local)  ·  Gemini  ·  Claude  ·  Mock", 2],
      ["Data", "dial.py · conditions.py · dataset.py (seeded)  ·  data/real/labels.csv", 3],
    ].forEach(([h, t, k], i) => {
      const y = 1.7 + i * 0.8;
      s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y, w: 6.6, h: 0.66, rectRadius: 0.05, fill: { color: TH.layers[k] }, line: { color: TH.layerLine, width: 0.5 } });
      T(s, h, { x: 0.72, y, w: 1.7, h: 0.66, fontSize: 13, bold: true, color: TH.layerText[k], valign: "middle" });
      T(s, t, { x: 2.4, y, w: 4.6, h: 0.66, fontSize: 10, color: TH.layerText[k], valign: "middle" });
    });
    card(s, 7.35, 1.7, 2.15, 3.06, true);
    badge(s, "shield", 7.55, 1.88, 0.5, true);
    T(s, [
      { text: "Quality", options: { bold: true, fontSize: 13.5, color: ACC, breakLine: true } },
      { text: "65 unit tests", options: { breakLine: true } },
      { text: "26 planted bugs, all caught", options: { breakLine: true } },
      { text: "Docker: same results on Linux", options: { breakLine: true } },
      { text: "config.json: one seed for everything" },
    ], { x: 7.55, y: 2.5, w: 1.85, h: 2.2, fontSize: 10.5, color: SUB, valign: "top", paraSpaceAfter: 6 });
    T(s, "A new model is one adapter class; a new condition is one function.", { x: 0.5, y: 4.97, w: 9, h: 0.3, fontSize: 11.5, italic: true, color: SUB });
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
      ...chartBase, x: 0.4, y: 1.6, w: 5.9, h: 3.72, barDir: "col", barGapWidthPct: 60, chartColors: [SEC, TER, ACC],
      dataLabelPosition: "outEnd", dataLabelFontSize: 11, valAxisLabelFormatCode: '0"%"', valAxisLabelFontSize: 9, catAxisLabelFontSize: 11,
      valGridLine: { color: TH.grid, size: 0.5 },
    });
    [
      ["Counterweight needle", `Same dial and reading, only the needle shape changes: Qwen falls from ${pct(qb.syn.clean)} to ${pct(qb.syn.counterweight)}.`, true],
      ["Gauges at rest", `${qb.real.zeros} of 84 real gauges read 0. Qwen got ${qb.real.zero_ok}, Gemma ${gb.real.zero_ok}: both read the counterweight.`, false],
      ["Rounding", "All 800 of Qwen's synthetic answers are multiples of 5: it skips the minor ticks.", false],
    ].forEach(([h, t, hot], i) => {
      const y = 1.7 + i * 1.2;
      card(s, 6.55, y, 2.95, 1.06, hot);
      T(s, h, { x: 6.72, y: y + 0.09, w: 2.65, h: 0.3, fontSize: 12.5, bold: true, color: hot ? ACC : TEXT });
      T(s, t, { x: 6.72, y: y + 0.38, w: 2.65, h: 0.66, fontSize: 10.5, color: SUB, valign: "top" });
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
      ...chartBase, x: 0.4, y: 1.6, w: 6.1, h: 3.72, barDir: "bar", barGapWidthPct: 45, chartColors: [SEC, ACC],
      catAxisOrientation: "maxMin", valAxisHidden: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, catAxisLabelFontSize: 11,
      valGridLine: { style: "none" },
    });
    [
      ["Harmless", "Glare, tilt, rotation, low light and low contrast barely move accuracy.", false],
      ["Harmful", `Blur (${pct(qb.syn.blur)}) and above all the counterweight needle (${pct(qb.syn.counterweight)}).`, false],
      ["A prompt is not a fix", `Explaining the counterweight cut accuracy from ${pct(qb.syn.all)} to ${pct(qh.syn.all)}. The 95% ranges do not overlap.`, true],
    ].forEach(([h, t, hot], i) => {
      const y = 1.7 + i * 1.2;
      card(s, 6.75, y, 2.75, 1.06, hot);
      T(s, h, { x: 6.92, y: y + 0.09, w: 2.45, h: 0.3, fontSize: 12.5, bold: true, color: hot ? ACC : TEXT });
      T(s, t, { x: 6.92, y: y + 0.38, w: 2.45, h: 0.66, fontSize: 10.5, color: SUB, valign: "top" });
    });
  }

  // 11. Limitations and next steps
  {
    const s = slide("Limitations and next steps", "What the results don't show yet, and what comes next");
    [
      ["info", "Honest limits", false, ["84 real photos: 95% ranges about ±7 points wide", "Two small open models (4B and 7B parameters)", "Labels by one annotator, checked by one person", "One synthetic dial design and scale range"]],
      ["flag", "Roadmap to the finals", true, ["Large hosted models: Gemini adapter already built", "More gauge types, including our own photos", "Test a fix: locate the needle tip first, then read", "Package the counterweight test as a model screen"]],
    ].forEach(([k, h, hot, pts], i) => {
      const x = 0.5 + i * 4.6;
      card(s, x, 1.7, 4.4, 3.58, hot);
      badge(s, k, x + 0.25, 1.9, 0.5, hot);
      T(s, h, { x: x + 0.9, y: 1.9, w: 3.3, h: 0.5, fontSize: 15, bold: true, color: hot ? ACC : TEXT, valign: "middle" });
      T(s, pts.map((t, j) => ({ text: t, options: { bullet: { indent: 12 }, breakLine: j < pts.length - 1 } })),
        { x: x + 0.25, y: 2.68, w: 3.95, h: 2.45, fontSize: 13, color: TH.list, valign: "top", paraSpaceAfter: 15 });
    });
  }

  // 12. Technologies
  {
    const s = slide("Technologies used", "Built on free, open tooling");
    [
      ["python", "Python 3.13", "whole pipeline, standard-library HTTP"], ["image", "Pillow + NumPy", "dial rendering and image conditions"],
      ["server", "Ollama", "local Qwen2.5-VL 7B and Gemma 3 4B"], ["cloud", "Hosted-model adapters", "Gemini (OpenAI-compatible) and Claude"],
      ["vial", "unittest + mutation testing", "65 tests, 26 planted bugs"], ["docker", "Docker", "same build and results on Linux"],
      ["wiki", "Wikimedia Commons API", "real gauge photos with licences"], ["robot", "Claude Code", "coding agent used to build it (declared)"],
    ].forEach(([k, h, t], i) => {
      const c = i % 2, r = Math.floor(i / 2), hot = i === 7;
      const x = 0.5 + c * 4.6, y = 1.7 + r * 0.9;
      card(s, x, y, 4.4, 0.78, hot);
      badge(s, k, x + 0.17, y + 0.14, 0.5, hot);
      T(s, h, { x: x + 0.85, y: y + 0.09, w: 3.45, h: 0.32, fontSize: 13, bold: true, color: hot ? ACC : TEXT });
      T(s, t, { x: x + 0.85, y: y + 0.4, w: 3.45, h: 0.3, fontSize: 10.5, color: SUB });
    });
  }

  // 13. Cost
  {
    const s = slide("Estimated implementation cost", "Runs end to end at zero cost");
    card(s, 0.5, 1.7, 3.3, 3.58, true);
    T(s, "$0", { x: 0.5, y: 2.0, w: 3.3, h: 1.4, align: "center", fontFace: LIGHT, fontSize: 88, color: ACC });
    T(s, "to run the whole benchmark", { x: 0.5, y: 3.5, w: 3.3, h: 0.4, align: "center", fontSize: 13, color: SUB });
    [
      ["server", "Open models run locally", "Ollama on a laptop GPU: about 1.5 to 2 hours per model for 800 images."],
      ["cloud", "No paid APIs needed", "Both models tested are open and free. Hosted-model adapters are ready but optional."],
      ["wiki", "Open-source tooling and data", "Python, Pillow, NumPy, Docker. Real photos are free-licensed from Wikimedia Commons."],
      ["redo", "Cheap to extend", "A new model is one adapter class; cached replies make reruns free."],
    ].forEach(([k, h, t], i) => {
      const y = 1.72 + i * 0.9;
      badge(s, k, 4.15, y + 0.04, 0.46, false);
      T(s, h, { x: 4.8, y, w: 4.7, h: 0.32, fontSize: 13.5, bold: true });
      T(s, t, { x: 4.8, y: y + 0.33, w: 4.7, h: 0.48, fontSize: 10.5, color: SUB, valign: "top" });
    });
  }

  // 14. Deliverables
  {
    const s = slide("Hackathon requirements", "All five deliverables are in the repository");
    const rows = [
      ["Runnable source code", `README + Docker image, one-command runs:  ${REPO}`],
      ["Sample outputs", "results/: per-run reports, every raw model reply, comparison.md across models and prompts"],
      ["Validation evidence", "65 unit tests incl. end-to-end; 26 planted bugs all caught; Windows and Docker; fresh-clone test; manual fixes documented"],
      ["Technical explanation", "TECHNICAL.md: design decisions, assumptions, reused components, model choices, limitations, findings"],
      ["Walkthrough demo", VIDEO ? `Pipeline end to end (generate, query, score, compare, validate):  ${VIDEO}` : "Video of the pipeline end to end: generate, query, score, compare, validate"],
    ];
    const head = (t) => ({ text: t, options: { bold: true, color: TH.theadText, fill: { color: TH.thead }, fontSize: 10.5, charSpacing: 1 } });
    const rowH = 0.6, tY = 1.7;
    s.addTable([[head(""), head("DELIVERABLE"), head("WHERE IT IS")]].concat(rows.map(([a, b], i) => {
      const fill = { color: i % 2 ? TH.alt : CARD };
      return [{ text: "", options: { fill } }, { text: a, options: { bold: true, color: TEXT, fill } }, { text: b, options: { color: SUB, fill } }];
    })), { x: 0.5, y: tY, w: 9.0, colW: [0.5, 2.2, 6.3], fontSize: 10.5, fontFace: BODY, border: { type: "solid", pt: 0.5, color: CARD_LINE }, rowH: [0.4].concat(rows.map(() => rowH)), valign: "middle", margin: [0.03, 0.1, 0.03, 0.1] });
    rows.forEach((_, i) => s.addImage({ data: OK, x: 0.62, y: tY + 0.4 + i * rowH + (rowH - 0.26) / 2, w: 0.26, h: 0.26 }));
  }

  // 15. Thank you
  {
    const s = pres.addSlide();
    s.background = { path: A("bg_11.png") };
    T(s, [{ text: `Team ${TEAM_NAME}:  `, options: { color: "B8C4D6" } }, { text: `${TEAM_LEAD} (lead), ${TEAM_MEMBERS}`, options: { color: "FFFFFF", bold: true } }],
      { x: 1.12, y: 4.86, w: 6.5, h: 0.26, fontSize: 11, valign: "top" });
    const links = [{ text: "Code, results and reports:  ", options: { color: "B8C4D6" } }, { text: REPO, options: { color: "FFFFFF", bold: true, breakLine: !!VIDEO } }];
    if (VIDEO) links.push({ text: "Walkthrough video:  ", options: { color: "B8C4D6" } }, { text: VIDEO, options: { color: "FFFFFF", bold: true } });
    T(s, links, { x: 1.12, y: 5.12, w: 6.0, h: 0.5, fontSize: 11, valign: "top", paraSpaceAfter: 3 });
    s.addNotes(NOTES[14]);
  }

  const out = path.join(__dirname, OUTFILE);
  await pres.writeFile({ fileName: out });
  console.log("Wrote", out);
}

main().catch((e) => { console.error(e); process.exit(1); });
