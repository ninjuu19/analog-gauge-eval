# Analog meter reading: vision model evaluation

Tests whether vision models can read the needle on round analog meter dials, and reports where they fail.

It runs on two datasets:

- **Synthetic dials** with an exact, known value, each rendered under eight conditions so one cause of failure can be tested at a time.
- **Real photos** of pressure gauges from Wikimedia Commons (84 usable out of 363, labelled one by one, every label checked by a person), to check whether the synthetic findings hold on real hardware.

## Results so far

Two open models through Ollama, on 800 synthetic dials and 84 real photos. Brackets are 95% confidence intervals.

| Model / prompt | Synthetic (±2 units) | Synthetic, counterweight needle | Real photos (±2% of span) | Real photos (±5%) |
|---|---|---|---|---|
| Qwen2.5-VL 7B / `baseline` | 59.0% (56–62) | 38.0% (29–48) | 13.1% (7–22) | 20.2% (13–30) |
| Qwen2.5-VL 7B / `pointer_hint` | 38.8% (35–42) | 29.0% (21–39) | 9.5% (5–18) | 19.0% (12–29) |
| Gemma 3 4B / `baseline` | 29.0% (26–32) | 27.0% (19–36) | 4.8% (2–12) | 7.1% (3–15) |
| Gemma 3 4B / `pointer_hint` | 32.4% (29–36) | 28.0% (20–37) | 1.2% (0–6) | 3.6% (1–10) |

- Every Qwen baseline answer (800/800) is a multiple of 5: it doesn't count minor ticks. Gemma mostly guesses round numbers and reads high.
- On real gauges both models read the counterweight end of the needle: of 48 gauges at rest on 0, Qwen read 4 correctly and Gemma none.
- Gauges that are not at 0 are hard too: Qwen gets 7 of 36 within ±2%.
- Explaining the counterweight and asking for tick counting did not help either model.

Details: [TECHNICAL.md, section 10](TECHNICAL.md#10-findings) and `results/comparison.md`.

The synthetic pipeline has three parts:

1. **Generate** synthetic dials with a known needle value, plus condition variants (glare, blur, in-plane rotation, perspective tilt, low light, low contrast, and a counterweighted needle like real Bourdon gauges have).
2. **Query** a vision model with each image and a fixed prompt. Retries on transient errors; every raw reply is logged.
3. **Score** predictions against true values within a tolerance, and write a report.

## Setup

Requires Python 3.10 or newer.

```powershell
pip install -r requirements.txt
```

Two real-model adapters are included:

- `ollama`: a free vision model running locally through [Ollama](https://ollama.com). No key needed.
- `anthropic`: Claude through the official Anthropic SDK. Needs credentials.

### Local model with Ollama

Install Ollama, then pull the vision model named in `config.json` (`evaluation.ollama.model`, default `qwen2.5vl:7b`, about 6 GB):

```powershell
ollama pull qwen2.5vl:7b
```

```powershell
python run_pipeline.py --adapter ollama
```

Use `--model qwen2.5vl:3b` (or any other Ollama vision model) on a machine with less memory. If Ollama runs somewhere other than `localhost:11434`, set `OLLAMA_HOST`.

### Claude

To use Claude, give the Anthropic SDK credentials. Never put a key in any file. Either sign in once with the Anthropic CLI (a Claude Console account, no key to copy):

```powershell
ant auth login
```

or set an API key for the current terminal:

```powershell
$env:ANTHROPIC_API_KEY = "your-key-here"
```

The default model is `claude-opus-5-5` at effort `high`. Thinking is always on for this model and counts against `max_tokens`, which is why `max_tokens` is 16000 even though the answer is one number. Refusal fallbacks to another model are deliberately off, so every scored answer comes from the model named in the report. A refusal is recorded as an error for that image.

### Gemini (optional)

Get a key from Google AI Studio and set it, then use `--adapter gemini` (model in `config.json`, default `gemini-3.8-flash`):

```powershell
$env:GEMINI_API_KEY = "your-key-here"
python run_real.py --adapter gemini
```

The free tier allows only about 20 requests per day per model. When the daily quota is reached the run stops with a message, and the next run resumes from the cached replies. `--conditions clean,counterweight` on `run_pipeline.py` limits a synthetic run to the conditions that matter most.

## Run the full pipeline

```powershell
python run_pipeline.py --adapter ollama      # or: --adapter anthropic
```

Without `--adapter`, the adapter from `config.json` is used. It defaults to `mock`, which always answers 50. Use it only to check that the pipeline runs.

Other options:

- `--model <id>`: override the model id of the chosen adapter.
- `--skip-generate`: reuse the existing images and labels.
- `--fresh`: ignore cached replies and call the model again.

- `--prompt-variant <name>`: which prompt from `evaluation.prompts` to send (`baseline` or `pointer_hint`).

Replies that succeeded in an earlier run are reused, so an interrupted run can be resumed. Failed replies are retried.

## Real photos

```powershell
python fetch_real_photos.py
```

Downloads every photo in the Wikimedia Commons pressure-gauge categories listed in the script (*Pressure gauges*, *Manometers*, *Bourdon gauge*, *Tyre pressure gauges*, *Vacuum gauges* and a few more; 363 files, 960 px wide, about 80 MB) to `data/real/images/`, and writes `data/real/manifest.csv` with the title, source page, licence and author of each one. The photos stay under their own licences and are not committed; this script fetches the same set again.

`data/real/labels.csv` marks each photo usable or not, with a reason, and for the 84 usable ones gives the true reading, the scale range and unit, and tags (`counterweight_needle`, `dual_scale`, `glare`, ...). See [TECHNICAL.md](TECHNICAL.md#real-photo-labels) for how they were labelled.

```powershell
python run_real.py --adapter ollama
python run_real.py --adapter ollama --prompt-variant pointer_hint
```

Real gauges have different ranges, so the error is scored as a percentage of each gauge's span. A reading within ±2% of span counts as correct (`--tolerance-pct`); ±5% is also reported.

## Read one image live

```powershell
python read_one.py data/real/images/real_1d4247c088.jpg --adapter ollama
```

Sends one image to the model with the same prompt, parser and scoring functions as the pipeline (real photos as % of span via `run_real.score`, synthetic dials via `scoring.is_correct`), and scores the answer if the image has a label. Tested in `tests/test_read_one.py`. `demo.ps1` walks through the whole project step by step (used for the demo video).

## Compare runs

```powershell
python compare.py
```

Writes `results/comparison.md`: one row per model and prompt variant, with synthetic accuracy per condition next to real-photo accuracy per tag.

## Outputs

| Folder / file | Contents |
|---|---|
| `data/images/` | Generated dial images |
| `data/labels/labels.csv` | True value and condition for each image |
| `data/previews/contact_sheet.png` | Visual check of the generated set |
| `results/synthetic/<model>__<variant>/report.md` | Overall accuracy, accuracy per condition, worst failures |
| `results/synthetic/<model>__<variant>/report.csv` | Same summary as a table |
| `results/synthetic/<model>__<variant>/predictions.csv` | One row per image: prediction, error, correct or not |
| `results/synthetic/<model>__<variant>/raw.jsonl` | Raw model replies, one JSON object per image |
| `data/real/manifest.csv`, `data/real/labels.csv` | Source and licence of each real photo; hand labels |
| `results/real/<model>__<variant>/` | `report.md`, `predictions.csv`, `summary.json`, `raw.jsonl` for the real photos |
| `results/comparison.md` | All runs side by side |

## Configuration

All settings are in `config.json`:

- `dataset.num_base_dials`: how many base dials to generate. Each base dial produces one image per condition.
- `evaluation.tolerance`: a reading counts as correct if it is within this many units of the true value.
- `evaluation.prompts`: the prompt variants; `evaluation.prompt_variant` picks the default. `baseline` asks for the number only; `pointer_hint` also says the pointer is the long thin end, not the counterweight, and to count minor ticks.
- `evaluation.max_retries` and `evaluation.retry_backoff_s`: retry policy for transient errors.
- `evaluation.worst_k`: how many failures to list in the report.
- `evaluation.adapter`: default adapter (`mock`, `ollama` or `anthropic`).
- `evaluation.ollama` and `evaluation.anthropic`: per-adapter settings (model id, host or key variable, timeouts). Keys are never stored here; `anthropic.api_key_env` only names the environment variable to read.
- `conditions`: which condition variants to generate (`clean`, `glare`, `blur`, `rotation`, `perspective`, `low_light`, `low_contrast`, `counterweight`).

The default set is 100 base dials x 8 conditions = 800 images.

## Adding a model

Subclass `VisionModel` in [src/analog_eval/models.py](src/analog_eval/models.py), implement `read_image(image_path, prompt)` and return a `ModelReply`, then register it in `build_model`. Raise `RetryableError` for transient failures, `ModelError` for permanent ones for a single image, and `SetupError` when the model can't be used at all (the run stops).

## Run with Docker

Build the image once:

```powershell
docker build -t analogg .
```

Run the mock pipeline, which needs no key. The outputs go to `data/` and `results/` on your machine:

```powershell
docker run --rm -v "${PWD}/data:/app/data" -v "${PWD}/results:/app/results" analogg
```

Run the tests and mutation check:

```powershell
docker run --rm -v "${PWD}/results:/app/results" analogg python validate.py
```

Run the real evaluation against Ollama running on the host machine:

```powershell
docker run --rm -e OLLAMA_HOST=http://host.docker.internal:11434 -v "${PWD}/data:/app/data" -v "${PWD}/results:/app/results" analogg python run_pipeline.py --adapter ollama
```

Or against Claude. `-e ANTHROPIC_API_KEY` passes the key from your current shell without writing it anywhere:

```powershell
docker run --rm -e ANTHROPIC_API_KEY -v "${PWD}/data:/app/data" -v "${PWD}/results:/app/results" analogg python run_pipeline.py --adapter anthropic
```

## Tests and validation

Run the unit tests only:

```powershell
python -m unittest discover -s tests -v
```

Run the full validation (unit tests plus a mutation check that plants 26 deliberate bugs and confirms the tests catch each one):

```powershell
python validate.py
```

The evidence is saved to `results/validation/`: `unit_tests.log`, `mutation_report.md` and `mutation_report.json`.

The tests cover:

- dial geometry, including checking that the needle angle measured from the rendered pixels matches the label;
- reproducibility and condition variants;
- the dataset writer;
- reply parsing and retries;
- the Ollama adapter against a local stub server (request format, truncated replies, missing model, server errors, Ollama not running);
- tolerance scoring, caching and the report;
- the counterweight needle (pointer at the label, wedge opposite), real-photo label loading and percent-of-span scoring, and the comparison table.

See [TECHNICAL.md](TECHNICAL.md) for design decisions, assumptions, model choices and limitations.
