import json
import random
import string
from collections import defaultdict
from pathlib import Path

SEED = 42
N_ROUNDS = 1000
MIN_LEN = 4
MAX_LEN = 10
MIN_FAMILY = 3
MAX_FAMILY = 6

ROOT = Path(__file__).resolve().parents[2]
WORDLIST_PATH = ROOT / "wordlists" / "scowl.txt"
OUT_PATH = ROOT / "rounds" / f"rounds_{N_ROUNDS}_anagrams_L{MIN_LEN}-{MAX_LEN}.jsonl"

ALPH = set(string.ascii_lowercase)

def normalize(w: str) -> str:
    return w.strip().lower()

def sig(s: str) -> str:
    return "".join(sorted(s))

def load_words(path: Path) -> list[str]:
    if not path.exists():
        raise FileNotFoundError(
            f"Word list not found: {path}\n"
            f"Create it from SCOWL and save as: {path}"
        )

    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            w = normalize(line)
            if not w:
                continue
            if any(ch not in ALPH for ch in w):
                continue
            if MIN_LEN <= len(w) <= MAX_LEN:
                out.append(w)
    return out

def build_anagram_families(words: list[str]) -> dict[str, list[str]]:
    fam = defaultdict(list)
    for w in words:
        fam[sig(w)].append(w)

    out = {}
    for k, ws in fam.items():
        uniq = sorted(set(ws))
        if MIN_FAMILY <= len(uniq) <= MAX_FAMILY:
            out[k] = uniq
    return out


def main() -> None:
    random.seed(SEED)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    words = load_words(WORDLIST_PATH)
    families = build_anagram_families(words)

    keys = list(families.keys())
    if len(keys) < N_ROUNDS:
        raise RuntimeError(
            f"Not enough anagram families with size in [{MIN_FAMILY},{MAX_FAMILY}] "
            f"for lengths {MIN_LEN}-{MAX_LEN}. Found {len(keys)}, need {N_ROUNDS}.\n"
            f"Try: larger SCOWL size, widen length range, or widen family size range."
        )

    random.shuffle(keys)
    chosen = keys[:N_ROUNDS]

    with open(OUT_PATH, "w", encoding="utf-8") as out:
        for i, k in enumerate(chosen):
            letters = list(k)
            random.shuffle(letters)
            bag = "".join(letters)

            solutions = families[k]
            rec = {
                "round_id": i,
                "letters": bag,
                "sig": k,
                "solutions": solutions,
                "n_solutions": len(solutions),
                "meta": {
                    "min_len": MIN_LEN,
                    "max_len": MAX_LEN,
                    "min_family": MIN_FAMILY,
                    "max_family": MAX_FAMILY,
                    "seed": SEED,
                    "source": "scowl",
                },
            }

            out.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"Wrote {N_ROUNDS} rounds -> {OUT_PATH}")

if __name__ == "__main__":
    main()
