"""Anagram benchmark runner."""
import json
from datetime import datetime
from pathlib import Path
from statistics import mean

from config import (
    BASE_URL,
    MODEL_NAME,
    TEMPERATURE,
    MAX_TOKENS,
    ROUNDS_JSONL,
    OUT_DIR,
    WRITE_FAILURES_JSONL,
    FAILURES_MAX_CHARS,
)
from lmstudio_client import LMStudioClient
from parse import parse_model_outputs
from evaluator import evaluate_anagrams
from writer import Writers
from prompts import SYSTEM_PROMPT, format_user_prompt
from rounds import iter_rounds


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    writers = Writers(
        csv_path=OUT_DIR / f"bench_anagrams_{stamp}.csv",
        json_path=OUT_DIR / f"bench_anagrams_{stamp}.jsonl",
        failures_path=OUT_DIR / f"bench_anagrams_failures_{stamp}.jsonl" if WRITE_FAILURES_JSONL else None,
    )

    client = LMStudioClient()

    latencies = []
    precisions = []
    recalls = []
    ok_rounds = 0
    total = 0
    start_time = datetime.now()

    print(f"Starting anagram benchmark...")
    print(f"  Model: {MODEL_NAME}")
    print(f"  Temperature: {TEMPERATURE}")
    print(f"  Max tokens: {MAX_TOKENS}")
    print(f"  Rounds file used: {ROUNDS_JSONL}")
    print()

    for r in iter_rounds(ROUNDS_JSONL):
        total += 1

        user_payload = format_user_prompt(r.letters, r.sig)
        try:
            raw_text, finish_reason, latency_ms = client.call_anagram(
                system_prompt=SYSTEM_PROMPT,
                user_payload=user_payload,
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS,
            )
        except Exception as e:
            print(f"ERROR on round {r.round_id}: {e}")
            writers.append_csv_row({
                "round_id": r.round_id,
                "latency_ms": -1,
                "finish_reason": "error",
                "parse_error": str(e),
                "n_pred": 0,
                "n_correct": 0,
                "n_solutions": r.n_solutions,
                "precision": 0.0,
                "recall": 0.0,
                "invalid_signature_count": 0,
                "duplicates_dropped": 0,
                "unknown_words": 0,
            })
            continue

        outputs, parse_err = parse_model_outputs(raw_text)

        n_pred, n_correct, precision, recall, diag = evaluate_anagrams(
            predicted_words=outputs,
            sig=r.sig,
            solutions=r.solutions,
        )

        row = {
            "round_id": r.round_id,
            "latency_ms": latency_ms,
            "finish_reason": finish_reason or "",
            "parse_error": parse_err or "",
            "n_pred": diag["n_pred"],
            "n_correct": diag["n_correct"],
            "n_solutions": diag["n_solutions"],
            "precision": diag["precision"],
            "recall": diag["recall"],
            "invalid_signature_count": diag["invalid_signature_count"],
            "duplicates_dropped": diag["duplicates_dropped"],
            "unknown_words": diag["unknown_words"],
        }
        writers.append_csv_row(row)

        json_record = {
            "round_id": r.round_id,
            "letters": r.letters,
            "signature": r.sig,
            "solutions": r.solutions,
            "latency_ms": latency_ms,
            "finish_reason": finish_reason,
            "parse_error": parse_err,
            "parsed_outputs": outputs,
            "metrics": {
                "precision": diag["precision"],
                "n_correct": diag["n_correct"],
                "n_pred": diag["n_pred"],
                "recall": diag["recall"],
                "n_solutions": diag["n_solutions"],
                "invalid_signature_count": diag["invalid_signature_count"],
                "duplicates_dropped": diag["duplicates_dropped"],
                "unknown_words": diag["unknown_words"],
            },
        }
        writers.append_json_record(json_record)

        if parse_err is None:
            ok_rounds += 1
            latencies.append(latency_ms)
            precisions.append(precision)
            recalls.append(recall)

        if writers.failures_path and (parse_err is not None or n_correct == 0):
            writers.append_failure({
                "round_id": r.round_id,
                "letters": r.letters,
                "sig": r.sig,
                "solutions": r.solutions,
                "raw_text": raw_text[:FAILURES_MAX_CHARS],
                "parse_error": parse_err,
                "finish_reason": finish_reason,
                "latency_ms": latency_ms,
                "metrics": diag,
            })

        elapsed = (datetime.now() - start_time).total_seconds()
        print(f"Round {total}/1000. Finish reason: {finish_reason or 'N/A'}. "
              f"Latency: {latency_ms}ms. Total time elapsed: {elapsed:.1f}s")

    print()
    print("=" * 50)
    print("SUMMARY")
    print("=" * 50)
    print(f"Total rounds attempted:  {total}")
    print(f"Rounds parsed successfully: {ok_rounds}")

    if ok_rounds > 0:
        print(f"Avg latency_ms:          {mean(latencies):.1f}")
        print(f"Avg precision:           {mean(precisions):.4f}")
        print(f"Avg recall:              {mean(recalls):.4f}")
    else:
        print("No rounds parsed successfully")

    print()
    print(f"CSV output:   {writers.csv_path}")
    print(f"JSON output:  {writers.json_path}")
    if writers.failures_path:
        print(f"Failures log: {writers.failures_path}")
    print("=" * 50)


if __name__ == "__main__":
    main()

