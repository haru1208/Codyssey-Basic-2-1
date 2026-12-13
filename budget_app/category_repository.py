import json
import os
from pathlib import Path


class CategoryRepository:

    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "categories.json"

    def load(self):
        if not self.file_path.exists():
            return []

        with open(self.file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def save(self, categories):
        temp_path = self.data_dir / "categories.tmp"

        try:
            with open(temp_path, "w", encoding="utf-8") as file:
                json.dump(
                    categories,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            os.replace(temp_path, self.file_path)

        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise