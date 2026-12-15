import json
import os
from dataclasses import asdict
from pathlib import Path

from budget_app.models import RecurringRule


class RecurringRepository:

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.file_path = self.data_dir / "recurring.jsonl"
        self.legacy_path = self.data_dir / "recurring.json"
        self._migrate_legacy_file()

    def _migrate_legacy_file(self) -> None:
        if self.file_path.exists():
            if not self.legacy_path.exists():
                return

            # A populated JSONL file is authoritative. If it is empty, preserve
            # the older JSON data by migrating it before removing the legacy file.
            if self.file_path.stat().st_size > 0:
                self.load_all()
                self.legacy_path.unlink()
                return

            self.file_path.unlink()

        if not self.legacy_path.exists():
            return

        with open(self.legacy_path, "r", encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list):
            raise ValueError("기존 반복 내역 파일 형식이 올바르지 않습니다.")

        rules = [RecurringRule(**record) for record in records]
        self.save_all(rules)
        self.legacy_path.unlink()

    def load_all(self) -> list[RecurringRule]:
        if not self.file_path.exists():
            return []

        rules = []

        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                for line_number, line in enumerate(file, start=1):
                    if not line.strip():
                        continue
                    record = json.loads(line)
                    rules.append(RecurringRule(**record))

            return rules

        except (json.JSONDecodeError, TypeError, KeyError) as error:
            raise ValueError(
                f"반복 내역 파일을 읽을 수 없습니다: {error}"
            ) from error

    def save_all(self, rules: list[RecurringRule]) -> None:
        temp_path = self.data_dir / "recurring.tmp"

        try:
            with open(temp_path, "w", encoding="utf-8", newline="\n") as file:
                for rule in rules:
                    file.write(
                        json.dumps(
                            asdict(rule),
                            ensure_ascii=False
                        ) + "\n"
                    )

            os.replace(temp_path, self.file_path)

        except Exception:
            temp_path.unlink(missing_ok=True)
            raise

    def add(self, rule: RecurringRule) -> None:
        rules = self.load_all()

        if any(existing.id == rule.id for existing in rules):
            raise ValueError("이미 등록된 반복 규칙입니다.")

        rules.append(rule)
        self.save_all(rules)
