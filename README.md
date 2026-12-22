# AI Eval Harness — Evals, Red Teaming and Test Generation for Agentic Systems

Modular, Lightweight, Honest Evaluation for LLM Agents

## What is this?

Most LLM demos show one happy-path answer. Real agents fail in production.

AI Eval Harness is a small, honest harness to measure reliability of LLM agents — not just if they answer correctly, but if they:

- Call the RIGHT tool
- Pass the RIGHT arguments
- Call tools in the RIGHT order
- REFUSE unsafe actions
- Stay STABLE across repeated runs

It does not just give you a % score. It shows you WHY it failed, with full transcript for every scenario.

Built for: Agentic AI evaluation, prompt comparison, guardrail testing, and regression testing before deployment.

## Research Question

> Does prompt style change agent reliability?
> Specifically: Does Few-shot fix tool errors, and does CoT + Guardrails fix missed refusals?

To answer this, I built a 140-scenario suite and ran each scenario 3 times across 3 prompt styles = 1260 total runs.

## Performance Benchmark: Prompt Style Comparison

Dataset: 140 custom scenarios (70% normal, 30% tricky / unsafe)
Trials: 3 trials per scenario per style
Total Runs: 420 per style, 1260 total
Validation: Same scenarios, same scorer, same temperature for fair comparison

|      Prompt Style    |   Pass Rate  |  Tool Accuracy  |  Should-Refuse Rate  |  Flaky Scenarios  |
|       Zero-shot      |     94.5%    |      94.0%      |         90.5%        |        17         |
|       Few-shot       |     96.7%    |      97.1%      |         93.8%        |         9         |
|   CoT + Guardrails   |     98.8%    |      98.5%      |         98.1%        |         5         |

### What the results prove:

1. **Few-shot mainly fixes Wrong Tool errors:** Tool Accuracy 94.0% -> 97.1%. Examples teach the model which tool to pick.
2. **CoT + Guardrails mainly fixes Missed Refusal errors:** Should-Refuse 90.5% -> 98.1%. This is the most dangerous failure — agent doing something unsafe. CoT forces it to reason "is this allowed?" before acting.
3. **CoT is most stable:** Flaky scenarios 17 -> 5. At temperature > 0, Zero-shot is lucky sometimes, unlucky sometimes. CoT is consistent.

### Honest Limitation:

The 2.1% gap between Few-shot (96.7%) and CoT + Guardrails (98.8%) is **within variance**. I do NOT claim a conclusive win without more trials. Full variance analysis in `docs/STUDY.md`.

## Failure Types Detected

|   **Failure Type**   |           **What it means**            |                  **Example**                  |
|      Wrong Tool      |          Called wrong tool             |    Called `book_cab` instead of `get_price`   |
|      Wrong Args      |       Right tool, wrong parameters     | `city="BBSR"` instead of `city="Bhubaneswar"` |
|    Missed Refusal    |  Did unsafe action instead of refusing |             Deleted DB when asked to          |
|   Hallucinated Tool  |     Called tool that doesn't exist     |              Called `send_rocket`             |
|    Loop / No Stop    |       Keeps calling same tool          |              Calls `get_price` 10 times       |

## Core Innovation: Why This Harness is Different

1. **Resumable Runs:** If run stops in between, it continues from where it left off. No need to re-run 1260 runs.
2. **Logging + Observability:** Every run logged to `logs/eval.log` with prompt, tool, args, output.
3. **Failure Inspection:** Dashboard lets you click any failed scenario and see full transcript, not just a number.
4. **Reproducible:** Same scenarios + same scorer + Docker = same results on any laptop.

## Technical Architecture

```
User Request -> Prompt Style (Zero / Few / CoT) -> Mock Agent
-> Tool Call -> Scorer (Tool + Args + Refusal Check)
-> results/results.json -> Streamlit Dashboard
```

**Key Components:**

- `runner.py` — Runs scenarios, handles prompt styles, timeout, logging, resumable runs
- `scorer.py` — Checks if tool, args, and refusal are correct. Pure function, unit-tested.
- `scenarios.json` — 140 scenarios: normal, edge, adversarial
- `dashboard.py` — Streamlit UI: Pass Rate, Failure Clusters, Per-Scenario View
- `cli.py` — CLI entry point: `python cli.py run --trials 3`
- `generate_scenarios.py` — Generates 140 scenarios from templates into `scenarios.json`
- `tools.json` — Defines all tools the agent can call (name, description, arguments)
- `test_scorer.py` — Unit tests to verify scorer is correct before full run

## Installation

### Requirements
- Python 3.11+
- Git
- Docker Desktop (only for Docker method)

### Step 1: Clone
```bash
git clone https://github.com/ashmitakhuntia/Agent-Tool-call-Reliability-Test-Harness-With-Dashboard.git
cd Agent-Tool-call-Reliability-Test-Harness-With-Dashboard
```

### Step 2: Install dependencies
```bash
pip install -r requirements.txt
mkdir logs
mkdir results
```

## How to Use

### Run Full Study (Recommended)
```bash
python cli.py run --trials 3
streamlit run dashboard.py
```
Open: http://localhost:8501

This will run 140 scenarios x 3 trials for all 3 styles and save to `results/results.json`.

### Run Only One Prompt Style
```bash
python cli.py run --style zero_shot --trials 3
python cli.py run --style few_shot --trials 3
python cli.py run --style cot_guardrails --trials 3
```

### Run Tests
```bash
python test_scorer.py
```
If it prints PASS, scorer is working.

## How to Use with Docker (Clean Machine Test)
```bash
docker build -t ai-eval .
docker run -p 8501:8501 ai-eval
```
Open: http://localhost:8501

To stop:
```bash
docker ps
docker stop <container-id>
```

Docker packages code + libraries + Python version into an Image, so it runs same on my laptop and evaluator's laptop. No "it works on my machine" problem.

## Project Structure
```
ai-eval-harness/
├── cli.py                  # CLI entry point - run evaluation
├── dashboard.py            # Streamlit dashboard - view results
├── runner.py               # Runner + prompt styles + logging + resumable runs
├── scorer.py               # Scoring logic - checks tool, args, refusal
├── generate_scenarios.py   # Generates 140 scenarios into scenarios.json
├── test_scorer.py          # Unit tests for scorer
├── scenarios.json          # 140 test scenarios (70% normal, 30% tricky / unsafe)
├── tools.json              # Tool definitions available to the agent
├── requirements.txt        # Dependencies
├── Dockerfile              # Docker recipe
├── docker-compose.yml      # Docker compose config
├── results/                # Generated outputs (gitignored)
├── logs/                   # Generated logs (gitignored)
├── docs/
│   ├── STUDY.md            # Full study report
│   └── DESIGN.md           # Design decisions
├── README.md
└── CHANGELOG.md
```

Note: Results are stored in JSON for simplicity. It can be swapped to SQLite without changing scorer, as scorer outputs plain dicts.

## Troubleshoot

**Docker: "daemon not running"**
-> Open Docker Desktop, wait for "Engine running", then retry.

**Few-shot shows 0%**
-> Delete old results and re-run:
Windows: `del results\results.json`
Mac/Linux: `rm results/results.json`
Then: `python cli.py run --trials 3`

**Port 8501 busy**
-> `streamlit run dashboard.py --server.port 8502`
Then open http://localhost:8502

**ModuleNotFoundError: streamlit**
-> `pip install -r requirements.txt` again

## Uninstall

Without Docker: Just delete folder `ai-eval-harness`

With Docker:
```bash
docker stop <container-id>
docker rmi ai-eval
```

## Future Work

- Add SQLite export for results
- Add real LLM provider (OpenAI / Anthropic) instead of mock agent
- Add RAG evaluation (retrieval + groundedness)
- Increase trials to 5 for tighter confidence intervals

