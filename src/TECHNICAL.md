# Technical Overview

This benchmark evaluates LLMs on exact anagram solving via LM Studio's OpenAI-compatible API. It is deterministic (temperature 0.0), high token budget (max tokens 2000), and logs each round data for analysis.

## Architecture

Pipeline (per round):
1. Load round from JSONL (`round_id`, `letters`, `sig`, `solutions`).
2. Build prompts: `SYSTEM_PROMPT` + `format_user_prompt(letters, sig)`.
3. Call LM Studio (`chat.completions.create`) with low temperature and large `max_tokens`.
4. Parse model output into a list of strings (robust JSON extraction).
5. Evaluate exact anagram validity and compute metrics (precision/recall, diagnostics).
6. Write results to CSV + JSONL; optionally log parse/zero-correct failures to JSONL.

## Modules
- `src/config.py`: Runtime settings
  - `BASE_URL=http://127.0.0.1:1234/v1`, `MODEL_NAME=local-model`, `API_KEY=lm-studio`
  - `TEMPERATURE=0.0`, `MAX_TOKENS=2000`, etc.
  - Paths: rounds dataset, results directory, filenames
- `src/prompts.py`: Prompts
  - `SYSTEM_PROMPT`
  - `format_user_prompt(letters: str, sig: str) -> dict`
- `src/lmstudio_client.py`: API client
  - `call_anagram(system_prompt, user_payload, temperature, max_tokens) -> (raw_text, finish_reason, latency_ms)`
- `src/parse.py`: Output parsing
  - Extract JSON array of strings; handle fences/wrappers/imbalanced brackets.
- `src/evaluator.py`: Metrics
  - Validate `sorted(word)==sig`; dedup; compute precision/recall + diagnostics (invalid signature, duplicates, unknown words).
- `src/rounds.py`: Dataset loader
  - Iterates JSONL rounds into dataclass instances.
- `src/writer.py`: Outputs
  - CSV rows (per round), JSONL records (detailed), failures JSONL (optional).
- `src/run_benchmark.py`: Orchestrates full run and writes outputs.
- `src/smoke_test.py`: Small, debug-friendly runner.

## Evaluation

The evaluation engine (`src/evaluator.py`) measures how well a model solves anagrams through both standard metrics and diagnostic information.

### What We Measure

For each round, we validate that predicted words satisfy **exact anagram constraints**:
- Each word must use exactly the same set of letters as the input (character-level match).
- Formally: for each predicted word `w`, we require `sorted(w) == sorted(letters)`.
- We compare predictions against the SCOWL-derived ground truth solutions.

### Metrics Computed

**Precision** = (# correct predictions) / (# predicted words)
- Answers: "Of the words the model guessed, how many were actually valid?"
- Range: 0.0–1.0
- Example: Model predicts 4 words, 3 are in ground truth → precision = 0.75

**Recall** = (# correct predictions) / (# ground truth solutions)
- Answers: "Of all valid words, how many did the model find?"
- Range: 0.0–1.0
- Example: 5 valid solutions exist, model finds 3 → recall = 0.60

**n_pred** = total number of unique words predicted (after deduplication and filtering)
**n_solutions** = total number of ground-truth valid words

### Diagnostic Counters

To understand failure modes and model behavior, we track four diagnostic metrics:

1. **invalid_signature_count**: Words where `sorted(word) != sorted(letters)` 
   - Indicates the model produced letter-invalid outputs.
   - Example: Given letters "tap", predicting "bad" (different letters).

2. **duplicates_dropped**: Number of duplicate predictions removed before evaluation.
   - Models sometimes repeat the same word multiple times in JSON.
   - Example: `["palsy", "plays", "palsy"]` → 1 duplicate dropped.

3. **unknown_words**: Predictions valid by signature but not in SCOWL ground truth.
   - These are letter-correct but outside our dictionary.
   - Tracked separately because they reflect SCOWL coverage, not model error.
   - Example: "splay" is valid for letters "aplsy", but if SCOWL doesn't include it, it's counted as unknown (assuming the word is actually valid English).

4. **n_correct**: Count of predictions matching ground truth (used to compute precision/recall).

### Evaluation Workflow

For each round:
1. **Parse model output** into a list of strings (robust JSON extraction; see `src/parse.py`).
2. **Normalize** predicted words: lowercase, strip whitespace.
3. **Deduplicate**: Keep only unique words.
4. **Validate signature**: For each unique word, check `sorted(word) == sig`.
   - If invalid, increment `invalid_signature_count` and skip.
5. **Compare to ground truth**: 
   - Words in solutions → counted as correct.
   - Words not in solutions but valid by signature → counted as unknown.
6. **Compute metrics**: Precision, recall, and diagnostic counters.

### Interpretation Notes

- **Perfect round**: `precision = 1.0` and `recall = 1.0` (found all solutions, no wrong guesses).
- **Partial round**: `0 < n_correct < n_solutions` (found some, missed some).
- **Failed round**: `n_correct = 0` (found nothing or only invalid/unknown words).
- **High unknown_words count**: May indicate the model is generating valid but obscure words outside SCOWL. This is not necessarily a failure; it reflects limitations of the dictionary rather than model incompetence.

## Outputs
- CSV: `bench_anagrams_<timestamp>.csv` (round_id, latency_ms, finish_reason, parse_error, n_pred, n_correct, n_solutions, precision, recall, invalid_signature_count, duplicates_dropped, unknown_words)
- JSONL: `bench_anagrams_<timestamp>.jsonl` (full per-round record, including parsed outputs and metrics)
- Failures JSONL: `bench_anagrams_failures_<timestamp>.jsonl` (parse errors or `n_correct==0`)

## Dataset Generation

### SCOWL: The Word List Foundation

This benchmark uses **SCOWL** (Spell Checker Oriented Word Lists) as the authoritative source of English vocabulary. SCOWL is a widely respected, curated collection of English words originally designed for spell-checking and other NLP tasks. It aggregates and normalizes multiple public-domain and open-source word sources and provides configurable "sizes" (levels) that control how common or rare the included words are.

SCOWL is selected for three key properties:
1. **Reproducibility**: It is publicly available and stable, ensuring the benchmark can be reproduced with identical ground truth across different runs and setups.
2. **Practicality**: It represents a practical, well-maintained definition of "valid English words" for spell-checking and text analysis.
3. **Configurability**: Different size levels allow tuning between common words and more obscure terms.

### Round Generation Process

Rounds are created by the script `src/round_generation/generate_anagram_rounds.py`:

1. **Load word list**: Read the SCOWL-derived word list (`wordlists/scowl.txt`), filtering to letters 4–10 characters long (configurable via `MIN_LEN` and `MAX_LEN`).
2. **Build anagram families**: Group words by their signature (sorted characters). For example, "palsy", "plays", and "splay" all have signature "alpsy".
3. **Select families**: Keep only families with 3–6 words (configurable via `MIN_FAMILY` and `MAX_FAMILY`) to ensure variety without explosion.
4. **Shuffle and sample**: Randomly select 1000 families (configurable via `N_ROUNDS`).
5. **Generate rounds**: For each family, shuffle the letters to form the "bag" presented to the model. Record:
   - `round_id`: Unique identifier
   - `letters`: Shuffled bag of letters (what the model sees)
   - `sig`: Canonical sorted form (reference)
   - `solutions`: Ground-truth valid words from SCOWL

Each round is output as a JSON line in `rounds/rounds_1000_anagrams_L4-10.jsonl`.

### SCOWL Limitations and "Unknown Words"

SCOWL is comprehensive but not exhaustive. It:
- Excludes some legitimate words, variants, and domain-specific terms.
- Depends on configuration choices (size level, dialect, etc.), which vary by distribution.
- Represents one curated snapshot of English vocabulary, not a universal standard.

As a result, during evaluation, models may produce letter-valid anagrams (words where `sorted(word) == sig`) that are not in our SCOWL-based ground truth. These are tracked separately as **"unknown words"** in the diagnostics to distinguish:
- **Dictionary coverage limitations** (valid English words outside SCOWL)
- **Actual model errors** (nonsensical or misspelled strings)

In the latest benchmark run, 21.4% of rounds contained at least one "unknown word" guess. This metric helps interpret precision and recall: a high count of unknown words suggests the model is finding valid words beyond SCOWL, not ultimately failing or abusing the rules. For a more complete evaluation, cross referencing against a larger lexicon would be valuable in future work.
