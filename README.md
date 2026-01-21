# Anagram LLM Benchmark Project

A minimal, production-ready benchmark to evaluate LLMs on exact anagram solving. It runs against LM Studio's local OpenAI-compatible API and logs per-round metrics to CSV and JSON files.

## Prerequisites
- Python 3.9+
- LM Studio running locally at http://127.0.0.1:1234/v1
- OpenAI Python SDK: `pip install openai`

## Configuration
See `src/config.py` for further detail. The main configuration parameters are:
- `BASE_URL = "http://127.0.0.1:1234/v1"`
- `MODEL_NAME = "local-model"`
- `API_KEY = "lm-studio"`
- `TEMPERATURE = 0.0`
- `MAX_TOKENS = 2000`
- `ROUNDS_JSONL` points to the rounds dataset

## Additional Documents
There is a technical documentation (see `src/TECHNICAL.md`) which covers the code in a little more detail.

And there is an analysis documentation (see `analysis/ANALYSIS.md`) which summarizes my results from my latest benchmark run.

## Quick Start
1) Verify setup to make sure you got everything:
```bash
python verify_setup.py
```

2) Run a small smoke test to make sure everything works properly(prints per-round details):
```bash
python src/smoke_test.py --debug --n 20
```

3) Run the full benchmark after you are sure everything works correctly:
```bash
python src/run_benchmark.py
```
Outputs will be written to `results/`:
- `bench_anagrams_<timestamp>.csv` (per-round metrics)
- `bench_anagrams_<timestamp>.jsonl` (per-round detailed records)
- `bench_anagrams_failures_<timestamp>.jsonl` (parse errors or zero-correct rounds)

4) Analyze your results by running the script:
```bash
python analysis/analyze_results.py
```

## Acknowledgements
- This project uses the SCOWL (Spell Checker Oriented Word Lists) word list by Kevin Atkinson.
Source: http://wordlist.aspell.net/scowl-readme/.
License: Public Domain / BSD-style (see SCOWL documentation for details).

- And also this project uses the OpenAI GPT-OSS-20B language model,
trained and released by OpenAI.
Source: https://openai.com/index/introducing-gpt-oss/.
License: OpenAI GPT-OSS license (see source for details)