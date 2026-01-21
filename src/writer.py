import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class Writers:
    csv_path: Path
    json_path: Optional[Path] = None
    failures_path: Optional[Path] = None
    _csv_initialized: bool = False

    def ensure_dirs(self) -> None:
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        if self.json_path is not None:
            self.json_path.parent.mkdir(parents=True, exist_ok=True)
        if self.failures_path is not None:
            self.failures_path.parent.mkdir(parents=True, exist_ok=True)

    def append_csv_row(self, row: Dict[str, Any]) -> None:
        self.ensure_dirs()
        fieldnames = list(row.keys())

        write_header = not self.csv_path.exists() or not self._csv_initialized
        with open(self.csv_path, "a", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            if write_header:
                w.writeheader()
                self._csv_initialized = True
            w.writerow(row)

    def append_json_record(self, record: Dict[str, Any]) -> None:
        if self.json_path is None:
            return
        self.ensure_dirs()
        with open(self.json_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False, indent=2) + "\n")

    def append_failure(self, record: Dict[str, Any]) -> None:
        if self.failures_path is None:
            return
        self.ensure_dirs()
        with open(self.failures_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
