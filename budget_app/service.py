import heapq
from collections.abc import Iterator
from datetime import datetime
from itertools import islice
from uuid import uuid4
from typing import TypedDict

from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.category_repository import CategoryRepository


class MonthlySummary(TypedDict):
    month: str
    income: int
    expense: int
    balance: int
    transaction_count: int
    top_expenses: list[tuple[str, int]]


def validate_date(date: str) -> None:
    try:
        parsed_date = datetime.strptime(date, "%Y-%m-%d")

        if parsed_date.date().isoformat() != date:
            raise ValueError

    except ValueError:
        raise ValueError("날짜는 YYYY-MM-DD 형식으로 입력하세요.") from None


def validate_month(month: str) -> None:
    try:
        parsed_month = datetime.strptime(month, "%Y-%m")

        if parsed_month.strftime("%Y-%m") != month:
            raise ValueError

    except ValueError:
        raise ValueError("월은 YYYY-MM 형식으로 입력하세요.") from None


def validate_amount(amount: int) -> None:
    if type(amount) is not int or amount <= 0:
        raise ValueError("금액은 1 이상의 정수여야 합니다.")


def validate_type(transaction_type: str) -> None:
    if transaction_type not in ("income", "expense"):
        raise ValueError("거래 유형은 income 또는 expense여야 합니다.")


def validate_category(
    category_repository: CategoryRepository,
    category: str
) -> None:
    if not category or category not in category_repository.load():
        raise ValueError(
            f"등록되지 않은 카테고리입니다: {category}. "
            "먼저 category add 명령으로 카테고리를 등록하세요."
        )


def add_transaction(
    repository: TransactionRepository,
    category_repository: CategoryRepository,
    date: str,
    transaction_type: str,
    category: str,
    amount: int,
    memo: str = "",
    tags: list[str] | None = None
) -> Transaction:

    validate_date(date)
    validate_type(transaction_type)
    validate_amount(amount)
    validate_category(category_repository, category)

    transaction = Transaction(
        id=str(uuid4()),
        date=date,
        type=transaction_type,
        category=category,
        amount=amount,
        memo=memo,
        tags=tags if tags is not None else []
    )

    repository.add(transaction)
    return transaction


def list_transactions(
    repository: TransactionRepository,
    limit: int = 10
) -> Iterator[Transaction]:

    validate_amount(limit)

    # Repository는 거래를 최신순으로 저장하므로 필요한 건수만 순차 전달한다.
    yield from islice(repository.read_all(), limit)


def find_transaction(
    repository: TransactionRepository,
    transaction_id: str
) -> Transaction:

    for transaction in repository.read_all():
        if transaction.id == transaction_id:
            return transaction

    raise ValueError("해당 ID의 거래가 존재하지 않습니다.")


def update_transaction(
    repository: TransactionRepository,
    category_repository: CategoryRepository,
    transaction_id: str,
    date: str,
    transaction_type: str,
    category: str,
    amount: int,
    memo: str = "",
    tags: list[str] | None = None
) -> Transaction:

    find_transaction(repository, transaction_id)

    validate_date(date)
    validate_type(transaction_type)
    validate_amount(amount)
    validate_category(category_repository, category)

    updated = Transaction(
        id=transaction_id,
        date=date,
        type=transaction_type,
        category=category,
        amount=amount,
        memo=memo,
        tags=tags if tags is not None else []
    )

    def modified_transactions() -> Iterator[Transaction]:
        inserted = False

        for transaction in repository.read_all():
            if transaction.id == transaction_id:
                continue

            if not inserted and updated.date >= transaction.date:
                yield updated
                inserted = True

            yield transaction

        if not inserted:
            yield updated

    repository.rewrite(modified_transactions())
    return updated


def delete_transaction(
    repository: TransactionRepository,
    transaction_id: str
) -> Transaction:

    deleted = find_transaction(repository, transaction_id)

    def remaining_transactions() -> Iterator[Transaction]:
        for transaction in repository.read_all():
            if transaction.id != transaction_id:
                yield transaction

    repository.rewrite(remaining_transactions())
    return deleted


def search_transactions(
    repository: TransactionRepository,
    from_date: str | None = None,
    to_date: str | None = None,
    category: str | None = None,
    transaction_type: str | None = None,
    q: str | None = None,
    tag: str | None = None
) -> Iterator[Transaction]:

    if from_date is not None:
        validate_date(from_date)

    if to_date is not None:
        validate_date(to_date)

    if from_date and to_date and from_date > to_date:
        raise ValueError("시작 날짜는 종료 날짜보다 늦을 수 없습니다.")

    if transaction_type is not None:
        validate_type(transaction_type)

    # Repository의 저장 순서를 그대로 유지하므로 list와 동일한 최신순이다.
    for transaction in repository.read_all():

        if from_date and transaction.date < from_date:
            continue

        if to_date and transaction.date > to_date:
            continue

        if category and transaction.category != category:
            continue

        if transaction_type and transaction.type != transaction_type:
            continue

        if q and q not in transaction.memo:
            continue

        if tag and tag not in transaction.tags:
            continue

        yield transaction


def monthly_summary(
    repository: TransactionRepository,
    month: str,
    top_n: int = 3
) -> MonthlySummary:

    validate_month(month)
    validate_amount(top_n)

    income = 0
    expense = 0
    transaction_count = 0
    category_expenses: dict[str, int] = {}

    for transaction in repository.read_all():

        if not transaction.date.startswith(month):
            continue

        transaction_count += 1

        if transaction.type == "income":
            income += transaction.amount

        elif transaction.type == "expense":
            expense += transaction.amount
            category = transaction.category
            category_expenses[category] = (
                category_expenses.get(category, 0) + transaction.amount
            )

    top_expenses = heapq.nlargest(
        top_n,
        category_expenses.items(),
        key=lambda item: item[1]
    )

    return {
        "month": month,
        "income": income,
        "expense": expense,
        "balance": income - expense,
        "transaction_count": transaction_count,
        "top_expenses": top_expenses
    }
