"""Collect the numbers the deck shows from results/ into deck/data.json."""
import csv, json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = [("Qwen2.5-VL 7B", "ollama_qwen2.5vl_7b"), ("Gemma 3 4B", "ollama_gemma3_4b"), ("Gemini 3.8 Flash", "gemini_gemini-3.8-flash")]

def syn(run):
    f = ROOT / "results/synthetic" / run / "report.csv"
    if not f.exists(): return None
    rows = {r["condition"]: r for r in csv.DictReader(open(f, encoding="utf-8"))}
    return {c: float(r["accuracy_pct"]) for c, r in rows.items() if r["accuracy_pct"] not in ("", None)} | {"_n": int(rows["all"]["n"])}

def real(run):
    f = ROOT / "results/real" / run / "predictions.csv"
    if not f.exists(): return None
    rows = list(csv.DictReader(open(f, encoding="utf-8")))
    if len(rows) < 84: return None
    ok = sum(r["correct"] == "True" for r in rows)
    w5 = sum(r["error_pct"] not in ("",) and abs(float(r["error_pct"])) <= 5 for r in rows)
    zeros = [r for r in rows if float(r["true_value"]) == 0]
    z0 = sum(r["predicted"] not in ("", "None") and float(r["predicted"]) == 0 for r in zeros)
    return {"acc2": 100 * ok / len(rows), "acc5": 100 * w5 / len(rows), "zeros": len(zeros), "zero_ok": z0, "n": len(rows)}

out = []
for label, run in RUNS:
    for v in ("baseline", "pointer_hint"):
        s, r = syn(f"{run}__{v}"), real(f"{run}__{v}")
        if s or r:
            out.append({"model": label, "variant": v, "syn": s, "real": r})
(ROOT / "deck/data.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
for o in out: print(o["model"], o["variant"], o["syn"] and {k: o["syn"][k] for k in ("all", "clean", "counterweight") if k in o["syn"]}, o["real"])
