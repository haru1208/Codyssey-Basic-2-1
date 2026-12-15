
import heapq
import json
import os
from pathlib import Path
from dataclasses import asdict
from typing import Iterator

from budget_app.models import Transaction


class TransactionRepository:

    def __init__(self, data_dir: str | Path = "data") -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.file_path = self.data_dir / "transactions.jsonl"
        self.file_path.touch(exist_ok=True)

    def add(self, transaction: Transaction) -> None:

        def ordered_transactions() -> Iterator[Transaction]:
            inserted = False

            for existing in self.read_all():
                if not inserted and transaction.date >= existing.date:
                    yield transaction
                    inserted = True

                yield existing

            if not inserted:
                yield transaction

        self.rewrite(ordered_transactions())

    def add_many(self, transactions: list[Transaction]) -> None:
        new_transactions = sorted(
            transactions,
            key=lambda transaction: transaction.date,
            reverse=True
        )

        self.rewrite(
            heapq.merge(
                new_transactions,
                self.read_all(),
                key=lambda transaction: transaction.date,
                reverse=True
            )
        )

    def read_all(self) -> Iterator[Transaction]:
        if not self.file_path.exists():
            return

        with open(self.file_path, "r", encoding="utf-8") as file:
            for line in file:
                record = json.loads(line)
                yield Transaction(**record)

    def rewrite(self, transactions: Iterator[Transaction]) -> None:
        temp_path = self.data_dir / "transactions.tmp"

        try:
            with open(temp_path, "w", encoding="utf-8") as file:
                for transaction in transactions:
                    data = asdict(transaction)
                    file.write(json.dumps(data, ensure_ascii=False) + "\n")

            os.replace(temp_path, self.file_path)

        except Exception:
            if temp_path.exists():
                temp_path.unlink()
            raise
