from pathlib import Path

BASE_URL = "http://127.0.0.1:1234/v1"
MODEL_NAME = "local-model"
API_KEY = "lm-studio"

TEMPERATURE = 0.0
MAX_TOKENS = 2000

ROOT = Path(__file__).resolve().parent.parent
ROUNDS_JSONL = ROOT / "rounds" / "rounds_1000_anagrams_L4-10.jsonl"
OUT_DIR = ROOT / "results"
CSV_FILENAME = "bench_anagrams_{stamp}.csv"
JSON_FILENAME = "bench_anagrams_{stamp}.jsonl"
WRITE_FAILURES_JSONL = True
FAILURES_MAX_CHARS = 2000
