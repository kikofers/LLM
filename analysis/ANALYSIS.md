# Benchmark Results Summary

Here we summarize and interpret the latest benchmark results, which were calculated in the script `analyze_results.py`:

- Total rounds analyzed: 1000.

- Speed:
  - Median latency: 4610 ms
  - Mean latency: 5211 ms
  - 90th percentile latency: 8848 ms
  - Max latency: 31776 ms

- Quality:
  - Mean precision: 0.7842
  - Mean recall: 0.4622
  - Mean guesses per round: 1.84

- Failure Modes:
  - Rounds with empty output: 90 (9.0%)
  - Rounds with guesses but 0 correct: 57 (5.7%)
  - Rounds with 1+ unknown words: 214 (21.4%)

- Summary:
  - Perfect rounds (100% precision & recall): 80 (8.0%)
  - Partial rounds (some correct): 773 (77.3%)
  - Failed rounds (0 correct): 147 (14.7%)
