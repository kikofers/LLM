import argparse
import sys
from pathlib import Path

from config import (
    MODEL_NAME,
    TEMPERATURE,
    MAX_TOKENS,
    ROUNDS_JSONL,
)
from lmstudio_client import LMStudioClient
from parse import parse_model_outputs
from evaluator import evaluate_anagrams
from prompts import SYSTEM_PROMPT, format_user_prompt
from rounds import iter_rounds


def run_smoke_test(debug: bool = False, n_rounds: int = 20) -> None:
    print(f"Anagram Benchmark - Smoke Test")
    print(f"Model: {MODEL_NAME}")
    print(f"Temperature: {TEMPERATURE}")
    print(f"Max tokens: {MAX_TOKENS}")
    print(f"Rounds to test: {n_rounds}")
    print(f"Debug: {debug}")
    print("=" * 60)
    print()

    client = LMStudioClient()

    total = 0
    parse_ok = 0
    eval_ok = 0

    for r in iter_rounds(ROUNDS_JSONL):
        if total >= n_rounds:
            break

        total += 1
        print(f"Round {total} (ID={r.round_id})")
        print(f"  Letters: {r.letters}")
        print(f"  Sig: {r.sig}")
        print(f"  Solutions: {r.solutions}")

        user_payload = format_user_prompt(r.letters, r.sig)
        try:
            raw_text, finish_reason, latency_ms = client.call_anagram(
                system_prompt=SYSTEM_PROMPT,
                user_payload=user_payload,
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS,
            )
        except Exception as e:
            print(f"  ERROR: {e}")
            print()
            continue

        print(f"  Latency: {latency_ms}ms")
        print(f"  Finish reason: {finish_reason}")

        outputs, parse_err = parse_model_outputs(raw_text)
        print(f"  Parse error: {parse_err or 'None'}")
        print(f"  Parsed outputs: {outputs}")

        if parse_err is None:
            parse_ok += 1
        else:
            if debug:
                print(f"  Raw output (first 200 chars):")
                print(f"    {repr(raw_text[:200])}")

        n_pred, n_correct, precision, recall, diag = evaluate_anagrams(
            predicted_words=outputs,
            sig=r.sig,
            solutions=r.solutions,
        )

        print(f"  Metrics:")
        print(f"    Precision: {precision:.3f} ({n_correct}/{n_pred})")
        print(f"    Recall: {recall:.3f} ({n_correct}/{r.n_solutions})")
        print(f"    Invalid sig: {diag['invalid_signature_count']}")
        print(f"    Duplicates dropped: {diag['duplicates_dropped']}")
        print(f"    Unknown words: {diag['unknown_words']}")

        if n_correct > 0:
            eval_ok += 1

        if debug:
            print(f"  Debug - Full raw output:")
            print(f"    {repr(raw_text)}")

        print()

    print("=" * 60)
    print(f"Summary: {total} rounds tested")
    print(f"  Parse-ok: {parse_ok}/{total}")
    print(f"  Eval-ok (n_correct > 0): {eval_ok}/{total}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Smoke test for anagram benchmark")
    parser.add_argument("--debug", action="store_true", help="Print debug output")
    parser.add_argument("--n", type=int, default=20, help="Number of rounds to test")
    args = parser.parse_args()

    try:
        run_smoke_test(debug=args.debug, n_rounds=args.n)
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(1)
