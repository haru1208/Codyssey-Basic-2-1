import csv
from pathlib import Path
from typing import (
    Iterable,
    Iterator,
    TypedDict,
    cast
)

from budget_app.models import Transaction
from budget_app.errors import CSVFormatError


class RequiredCSVRow(TypedDict):
    date: str | None
    type: str | None
    category: str | None
    amount: str | None


# memo, tags는 CSV에서 생략할 수 있는 선택 열입니다.
# NotRequired는 Python 3.11부터 제공되므로 3.10에서도 동작하도록
# total=False 상속 방식으로 선택 필드를 표현합니다.
class CSVRow(RequiredCSVRow, total=False):
    memo: str | None
    tags: str | None


CSV_FIELDNAMES: list[str] = [
    "date", "type", "category", "amount", "memo", "tags"
]


REQUIRED_COLUMNS: list[str] = [
    "date", "type", "category", "amount"
]


# CSV 내보내기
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


# CSV 가져오기 및 파일 구조 검증
def read_rows(
    csv_path: str | Path
) -> Iterator[tuple[int, CSVRow]]:

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file, strict=True)

        if reader.fieldnames is None:
            raise CSVFormatError(
                "CSV 파일이 비어 있습니다."
            )

        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise CSVFormatError(
                "CSV 헤더에 중복된 열이 있습니다."
            )

        missing = [
            column for column in REQUIRED_COLUMNS
            if column not in reader.fieldnames
        ]

        if missing:
            raise CSVFormatError(
                "CSV 헤더에 필수 열이 없습니다: "
                + ", ".join(missing)
            )

        for row in reader:

            if None in row:
                raise CSVFormatError(
                    f"{reader.line_num}행: "
                    "헤더보다 데이터 열이 많습니다."
                )

            yield reader.line_num, cast(CSVRow, row)