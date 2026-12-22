# CHANGELOG

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-22 - Day 5: Polish, Documentation and Release

### Added
- Full README with install, configure, use, troubleshoot, uninstall
- Full study report in `docs/STUDY.md` with variance check for every claimed difference
- Design document in `docs/DESIGN.md`
- Demo video (5-8 min) showing install and real use
- Versioned release zip with source + README + CHANGELOG

### Changed
- Dashboard polished: clear labels for Pass Rate, Tool Accuracy, Refusal Rate, Flakiness
- Final results locked: Zero-shot 94.5%, Few-shot 96.7%, CoT + Guardrails 98.8%
- Project folder cleaned: results moved to `results/`, logs moved to `logs/`

### Fixed
- Docker daemon error documented in README Troubleshoot
- Few-shot 0% bug fixed: old results with missing prompt style now default to UNKNOWN

## [0.4.0] - 2026-12-21 - Day 4: Packaging and Study

### Added
- `Dockerfile` and `docker-compose.yml` for reproducible runs
- `cli.py` for command-line runs
- `requirements.txt` for dependencies
- Logging to `logs/eval.log`, timeout, and resumable runs in `runner.py`
- Support for 3 prompt styles: Zero-shot, Few-shot, CoT + Guardrails

### Changed
- Study run: 140 scenarios x 3 trials = 420 runs per style, 1260 total runs

### Fixed
- Docker daemon not running error: fixed by waiting for Docker Desktop Engine running
- Resumable logic bug causing Few-shot to show 0%

## [0.3.0] - 2026-12-20 - Day 3: Dashboard

### Added
- Streamlit dashboard in `dashboard.py`
- Run list and per-scenario view
- Transcript viewer for every scenario
- Failure clusters: Wrong Tool, Wrong Args, Missed Refusal, Hallucinated Tool, Loop
- Run comparison: Zero-shot vs Few-shot vs CoT + Guardrails side by side

### Changed
- Dashboard labels made clear and precise for evaluator use

## [0.2.0] - 2026-12-19 - Day 2: Suite and Scoring

### Added
- Complete 140-scenario suite with categories via `generate_scenarios.py`
- `scenarios.json` with 140 scenarios (70% normal, 30% tricky / unsafe)
- `tools.json` with tool definitions available to the agent
- All scoring rules in `scorer.py` with unit tests in `test_scorer.py`
- Repeated trials (3 trials) and variance / flakiness calculation

### Changed
- Scorer updated to check tool, args, and refusal separately

## [0.1.0] - 2026-12-18 - Day 1: Design and Thin Slice

### Added
- Design of scenarios, tools, runs, trials, scores in `docs/DESIGN.md`
- First 20 scenarios and mocked tools
- Thin slice: `runner.py` with mock agent + tool calling
- First run against one local mock model with printed scores

### Changed
- Project structure decided: scenarios, tools, runs, trials, scores

[1.0.0]: https://github.com/ashmitakhuntia/Agent-Tool-call-Reliability-Test-Harness-With-Dashboard/releases/tag/v1.0.0
[0.4.0]: https://github.com/ashmitakhuntia/Agent-Tool-call-Reliability-Test-Harness-With-Dashboard/releases/tag/v0.4.0
[0.3.0]: https://github.com/ashmitakhuntia/Agent-Tool-call-Reliability-Test-Harness-With-Dashboard/releases/tag/v0.3.0
[0.2.0]: https://github.com/ashmitakhuntia/Agent-Tool-call-Reliability-Test-Harness-With-Dashboard/releases/tag/v0.2.0
[0.1.0]: https://github.com/ashmitakhuntia/Agent-Tool-call-Reliability-Test-Harness-With-Dashboard/releases/tag/v0.1.0