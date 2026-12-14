
import json
import os
from pathlib import Path


class BudgetRepository:

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "budgets.json"

    def load(self) -> dict[str, int]:
        if not self.file_path.exists():
            return {}

        with open(self.file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def save(self, budgets: dict[str, int]) -> None:
        temp_path = self.data_dir / "budgets.tmp"

        try:
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(
                    budgets,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            os.replace(temp_path, self.file_path)

        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise
