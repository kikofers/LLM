import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator


@dataclass
class AnagramRound:
    round_id: int
    letters: str
    sig: str
    solutions: list
    n_solutions: int


def iter_rounds(jsonl_path: Path) -> Iterator[AnagramRound]:
    if not jsonl_path.exists():
        raise FileNotFoundError(f"Rounds file not found: {jsonl_path}")
    
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            
            data = json.loads(line)
            yield AnagramRound(
                round_id=data["round_id"],
                letters=data["letters"],
                sig=data["sig"],
                solutions=data["solutions"],
                n_solutions=data["n_solutions"],
            )
