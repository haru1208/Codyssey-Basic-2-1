
import csv
from pathlib import Path
from typing import (
    Iterable,
    Iterator,
    NotRequired,
    TypedDict,
    cast
)

from budget_app.models import Transaction


class CSVRow(TypedDict):
    date: str | None
    type: str | None
    category: str | None
    amount: str | None
    memo: NotRequired[str | None]
    tags: NotRequired[str | None]


CSV_FIELDNAMES: list[str] = [
    "date", "type", "category", "amount", "memo", "tags"
]

REQUIRED_COLUMNS: list[str] = [
    "date", "type", "category", "amount"
]


def write_transactions(
    csv_path: str | Path,
    transactions: Iterable[Transaction]
) -> int:

    count = 0

    with open(csv_path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()

        for transaction in transactions:
            writer.writerow({
                "date": transaction.date,
                "type": transaction.type,
                "category": transaction.category,
                "amount": transaction.amount,
                "memo": transaction.memo,
                "tags": ",".join(transaction.tags),
            })
            count += 1

    return count


def read_rows(
    csv_path: str | Path
) -> Iterator[tuple[int, CSVRow]]:

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("CSV 파일이 비어 있습니다.")

        missing = [
            column for column in REQUIRED_COLUMNS
            if column not in reader.fieldnames
        ]

        if missing:
            raise ValueError(
                "CSV 헤더에 필수 열이 없습니다: " + ", ".join(missing)
            )

        for row in reader:
            yield reader.line_num, cast(CSVRow, row)
