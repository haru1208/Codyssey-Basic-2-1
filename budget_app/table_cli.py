
from budget_app.repository import TransactionRepository
from budget_app.service import (
    list_transactions,
    search_transactions
)
from budget_app.table_formatter import print_transactions_table


def handle_table_list(
    repository: TransactionRepository,
    limit: int = 10
) -> None:
    count = print_transactions_table(
        list_transactions(repository, limit)
    )

    if count == 0:
        print("거래 내역이 없습니다.")


def handle_table_search(
    repository: TransactionRepository,
    from_date: str | None = None,
    to_date: str | None = None,
    category: str | None = None,
    transaction_type: str | None = None,
    q: str | None = None,
    tag: str | None = None
) -> None:
    count = print_transactions_table(
        search_transactions(
            repository,
            from_date,
            to_date,
            category,
            transaction_type,
            q,
            tag
        )
    )

    if count == 0:
        print("검색 조건에 맞는 거래가 없습니다.")
    else:
        print(f"검색 결과: 총 {count}건")
