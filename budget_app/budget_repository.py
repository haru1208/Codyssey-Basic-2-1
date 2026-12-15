import json
import os
from pathlib import Path


class BudgetRepository:

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.file_path = self.data_dir / "budgets.jsonl"
        self.legacy_path = self.data_dir / "budgets.json"
        self._migrate_legacy_file()
        self.file_path.touch(exist_ok=True)

    def _migrate_legacy_file(self) -> None:
        if self.file_path.exists():
            if not self.legacy_path.exists():
                return

            # A populated JSONL file is authoritative. If it is empty, preserve
            # the older JSON data by migrating it before removing the legacy file.
            if self.file_path.stat().st_size > 0:
                self.load()
                self.legacy_path.unlink()
                return

            self.file_path.unlink()

        if not self.legacy_path.exists():
            return

        with open(self.legacy_path, "r", encoding="utf-8") as file:
            budgets = json.load(file)

        if not isinstance(budgets, dict):
            raise ValueError("기존 예산 파일 형식이 올바르지 않습니다.")

        records = []
        for month, amount in budgets.items():
            if not isinstance(month, str) or type(amount) is not int:
                raise ValueError("기존 예산 데이터 형식이 올바르지 않습니다.")
            records.append({"month": month, "amount": amount})

        self.save({record["month"]: record["amount"] for record in records})
        self.legacy_path.unlink()

    def load(self) -> dict[str, int]:
        if not self.file_path.exists():
            return {}

        budgets: dict[str, int] = {}

        with open(self.file_path, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                    month = record["month"]
                    amount = record["amount"]
                except (json.JSONDecodeError, KeyError, TypeError) as error:
                    raise ValueError(
                        f"예산 파일 {line_number}행 형식이 올바르지 않습니다."
                    ) from error

                if (
                    not isinstance(month, str)
                    or type(amount) is not int
                    or amount <= 0
                ):
                    raise ValueError(
                        f"예산 파일 {line_number}행의 데이터가 올바르지 않습니다."
                    )

                budgets[month] = amount

        return budgets

    def save(self, budgets: dict[str, int]) -> None:
        temp_path = self.data_dir / "budgets.tmp"

        try:
            with open(temp_path, "w", encoding="utf-8", newline="\n") as file:
                for month, amount in budgets.items():
                    file.write(
                        json.dumps(
                            {"month": month, "amount": amount},
                            ensure_ascii=False
                        ) + "\n"
                    )

            os.replace(temp_path, self.file_path)

        except Exception:
            temp_path.unlink(missing_ok=True)
            raise
