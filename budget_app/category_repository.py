import json
import os
from pathlib import Path


class CategoryRepository:

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.file_path = self.data_dir / "categories.jsonl"
        self.legacy_path = self.data_dir / "categories.json"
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
            categories = json.load(file)

        if not isinstance(categories, list) or not all(
            isinstance(category, str) for category in categories
        ):
            raise ValueError("기존 카테고리 파일 형식이 올바르지 않습니다.")

        self.save(categories)
        self.legacy_path.unlink()

    def load(self) -> list[str]:
        if not self.file_path.exists():
            return []

        categories = []

        with open(self.file_path, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                if not line.strip():
                    continue

                try:
                    record = json.loads(line)
                    category = record["name"]
                except (json.JSONDecodeError, KeyError, TypeError) as error:
                    raise ValueError(
                        f"카테고리 파일 {line_number}행 형식이 올바르지 않습니다."
                    ) from error

                if not isinstance(category, str):
                    raise ValueError(
                        f"카테고리 파일 {line_number}행의 이름이 올바르지 않습니다."
                    )

                categories.append(category)

        return categories

    def save(self, categories: list[str]) -> None:
        temp_path = self.data_dir / "categories.tmp"

        try:
            with open(temp_path, "w", encoding="utf-8", newline="\n") as file:
                for category in categories:
                    file.write(
                        json.dumps(
                            {"name": category},
                            ensure_ascii=False
                        ) + "\n"
                    )

            os.replace(temp_path, self.file_path)

        except Exception:
            temp_path.unlink(missing_ok=True)
            raise
