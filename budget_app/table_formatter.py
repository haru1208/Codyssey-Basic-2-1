
from collections.abc import Iterable
from unicodedata import east_asian_width

from budget_app.models import Transaction


WIDTHS = (36, 10, 8, 14, 14, 20, 18)
HEADERS = ("ID", "날짜", "유형", "카테고리", "금액", "메모", "태그")


def display_width(value: str) -> int:
    return sum(
        2 if east_asian_width(char) in ("F", "W") else 1
        for char in value
    )


def fit_text(value: str, width: int) -> str:
    if display_width(value) <= width:
        return value + " " * (width - display_width(value))

    result = ""
    used = 0

    for char in value:
        char_width = 2 if east_asian_width(char) in ("F", "W") else 1

        if used + char_width > width - 1:
            break

        result += char
        used += char_width

    result += "…"
    return result + " " * (width - used - 1)


def print_transactions_table(
    transactions: Iterable[Transaction]
) -> int:

    border = "+-" + "-+-".join("-" * width for width in WIDTHS) + "-+"

    def print_row(values: tuple[str, ...]) -> None:
        cells = [
            fit_text(value, width)
            for value, width in zip(values, WIDTHS)
        ]
        print("| " + " | ".join(cells) + " |")

    print(border)
    print_row(HEADERS)
    print(border)

    count = 0

    for transaction in transactions:
        values = (
            transaction.id,
            transaction.date,
            transaction.type,
            transaction.category,
            f"{transaction.amount:,}원",
            transaction.memo,
            ", ".join(transaction.tags)
        )

        print_row(values)
        count += 1

    print(border)
    return count
