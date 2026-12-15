
import json
import os
from dataclasses import asdict
from pathlib import Path

from budget_app.models import RecurringRule


class RecurringRepository:

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.file_path = self.data_dir / "recurring.json"

    def load_all(self) -> list[RecurringRule]:
        if not self.file_path.exists():
            return []

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                records = json.load(file)

            if not isinstance(records, list):
                raise ValueError("반복 내역 파일 형식이 올바르지 않습니다.")

            return [RecurringRule(**record) for record in records]

        except (json.JSONDecodeError, TypeError, KeyError) as e:
            raise ValueError(
                f"반복 내역 파일을 읽을 수 없습니다: {e}"
            ) from e

    def save_all(self, rules: list[RecurringRule]) -> None:
        temp_path = self.data_dir / "recurring.tmp"

        try:
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(
                    [asdict(rule) for rule in rules],
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            os.replace(temp_path, self.file_path)

        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise

    def add(self, rule: RecurringRule) -> None:
        rules = self.load_all()

        if any(existing.id == rule.id for existing in rules):
            raise ValueError("이미 등록된 반복 규칙입니다.")

        rules.append(rule)
        self.save_all(rules)
