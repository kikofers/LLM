import csv
import json
import statistics
from pathlib import Path
from typing import Dict, List, Tuple


def load_results(csv_path: Path) -> List[Dict]:
    results = []
    with open(csv_path, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            row['round_id'] = int(row['round_id'])
            row['latency_ms'] = int(row['latency_ms'])
            row['n_pred'] = int(row['n_pred'])
            row['n_correct'] = int(row['n_correct'])
            row['n_solutions'] = int(row['n_solutions'])
            row['precision'] = float(row['precision'])
            row['recall'] = float(row['recall'])
            row['unknown_words'] = int(row['unknown_words'])
            results.append(row)
    return results


def load_failures(jsonl_path: Path) -> List[Dict]:
    failures = []
    if jsonl_path.exists():
        with open(jsonl_path, 'r') as f:
            for line in f:
                if line.strip():
                    failures.append(json.loads(line))
    return failures


def percentile(data: List[float], p: float) -> float:
    sorted_data = sorted(data)
    idx = (p / 100.0) * (len(sorted_data) - 1)
    lower_idx = int(idx)
    upper_idx = min(lower_idx + 1, len(sorted_data) - 1)
    lower_val = sorted_data[lower_idx]
    upper_val = sorted_data[upper_idx]
    return lower_val + (upper_val - lower_val) * (idx - lower_idx)


def analyze_results(csv_path: Path, jsonl_path: Path = None) -> None:
    print("=" * 70)
    print("ANAGRAM BENCHMARK ANALYSIS")
    print("=" * 70)
    print()
    
    results = load_results(csv_path)
    failures = load_failures(jsonl_path) if jsonl_path else []
    
    if not results:
        print("No results found.")
        return
    
    total_rounds = len(results)
    print(f"Total rounds analyzed: {total_rounds}")
    print()
    
    print("SPEED METRICS")
    print("-" * 70)
    
    latencies = [r['latency_ms'] for r in results]
    
    median_latency = statistics.median(latencies)
    mean_latency = statistics.mean(latencies)
    p90_latency = percentile(latencies, 90)
    max_latency = max(latencies)
    
    print(f"  Median round latency:        {median_latency:.0f} ms")
    print(f"  Mean round latency:          {mean_latency:.0f} ms")
    print(f"  90th percentile latency:     {p90_latency:.0f} ms")
    print(f"  Max round latency:           {max_latency} ms")
    print()
    
    print("QUALITY METRICS")
    print("-" * 70)
    
    precisions = [r['precision'] for r in results]
    recalls = [r['recall'] for r in results]
    n_preds = [r['n_pred'] for r in results]
    
    mean_precision = statistics.mean(precisions)
    mean_recall = statistics.mean(recalls)
    mean_n_pred = statistics.mean(n_preds)
    
    print(f"  Mean precision:              {mean_precision:.4f}")
    print(f"  Mean recall:                 {mean_recall:.4f}")
    print(f"  Mean guesses per round:      {mean_n_pred:.2f}")
    print()
    
    print("FAILURE MODES")
    print("-" * 70)
    
    empty_output = sum(1 for r in results if r['n_pred'] == 0)
    
    guesses_but_zero_correct = sum(1 for r in results if r['n_pred'] > 0 and r['n_correct'] == 0)
    
    unknown_word_rounds = sum(1 for r in results if r['unknown_words'] > 0)
    
    print(f"  Rounds with empty output:    {empty_output} ({empty_output/total_rounds*100:.1f}%)")
    print(f"  Rounds with guesses but 0 correct:  {guesses_but_zero_correct} ({guesses_but_zero_correct/total_rounds*100:.1f}%)")
    print(f"  Rounds with 1+ unknown words: {unknown_word_rounds} ({unknown_word_rounds/total_rounds*100:.1f}%)")
    print()

    print("SUMMARY")
    print("-" * 70)
    
    perfect_rounds = sum(1 for r in results if r['n_correct'] == r['n_solutions'] and r['precision'] == 1.0)
    partial_rounds = sum(1 for r in results if r['n_correct'] > 0 and not (r['n_correct'] == r['n_solutions'] and r['precision'] == 1.0))
    failed_rounds = sum(1 for r in results if r['n_correct'] == 0)
    
    print(f"  Perfect rounds (100% precision & recall): {perfect_rounds} ({perfect_rounds/total_rounds*100:.1f}%)")
    print(f"  Partial rounds (some correct):           {partial_rounds} ({partial_rounds/total_rounds*100:.1f}%)")
    print(f"  Failed rounds (0 correct):               {failed_rounds} ({failed_rounds/total_rounds*100:.1f}%)")
    print()
    
    print("=" * 70)


def main():
    results_dir = Path(__file__).parent.parent / "results"
    
    if not results_dir.exists():
        print(f"Results directory not found: {results_dir}")
        return

    csv_files = sorted(results_dir.glob("bench_anagrams_*.csv"))
    if not csv_files:
        print("No benchmark CSV files found in results/")
        return
    
    latest_csv = csv_files[-1]
    print(f"Analyzing: {latest_csv.name}")
    print()

    failures_file = latest_csv.parent / latest_csv.name.replace("bench_anagrams_", "bench_anagrams_failures_")
    
    analyze_results(latest_csv, failures_file if failures_file.exists() else None)


if __name__ == "__main__":
    main()
