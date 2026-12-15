from budget_app.service import (
    add_transaction,
    list_transactions,
    find_transaction,
    delete_transaction,
    update_transaction,
    search_transactions,
    monthly_summary,
    validate_date,
    validate_type,
    validate_amount
)

from budget_app.category_service import (
    list_categories,
    add_category,
    remove_category
)

from budget_app.budget_service import (
    set_monthly_budget,
    get_monthly_budget,
    calculate_budget_usage
)

from budget_app.csv_service import (
    export_transactions,
    import_transactions
)

from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.category_repository import CategoryRepository
from budget_app.budget_repository import BudgetRepository


def handle_add(
    repository: TransactionRepository,
    category_repository: CategoryRepository
) -> None:

    categories = list_categories(category_repository)

    if not categories:
        raise ValueError(
            "등록된 카테고리가 없습니다. "
            "먼저 'python -m budget_app category add -name 카테고리명'으로 등록하세요."
        )

    while True:
        try:
            date = input("날짜(YYYY-MM-DD): ")
            validate_date(date)
            break
        except ValueError as e:
            print(e)

    while True:
        try:
            transaction_type = input("거래 유형(income/expense): ")
            validate_type(transaction_type)
            break
        except ValueError as e:
            print(e)

    categories = list_categories(category_repository)

    if not categories:
        raise ValueError("등록된 카테고리가 없습니다.")

    print("\n[카테고리 선택]")

    for index, category in enumerate(categories, start=1):
        print(f"{index}. {category}")

    while True:
        try:
            choice = int(input("카테고리 번호: "))

            if choice < 1 or choice > len(categories):
                print("목록에 있는 번호를 선택하세요.")
                continue

            category = categories[choice - 1]
            break

        except ValueError:
            print("카테고리 번호를 숫자로 입력하세요.")

    while True:
        try:
            amount = int(input("금액: "))
            validate_amount(amount)
            break
        except ValueError:
            print("금액은 1 이상의 정수로 입력하세요.")

    memo = input("메모: ")
    tags_input = input("태그(쉼표로 구분): ")

    tags = [
        tag.strip()
        for tag in tags_input.split(",")
        if tag.strip()
    ]

    transaction = add_transaction(
        repository=repository,
        category_repository=category_repository,
        date=date,
        transaction_type=transaction_type,
        category=category,
        amount=amount,
        memo=memo,
        tags=tags
    )

    print("거래 추가 완료")
    print(f"거래 ID: {transaction.id}")


def print_transaction(transaction: Transaction) -> None:
    print("-" * 50)
    print(f"ID: {transaction.id}")
    print(f"날짜: {transaction.date}")
    print(f"유형: {transaction.type}")
    print(f"카테고리: {transaction.category}")
    print(f"금액: {transaction.amount:,}원")
    print(f"메모: {transaction.memo}")
    print(f"태그: {', '.join(transaction.tags)}")


def handle_list(
    repository: TransactionRepository,
    limit: int = 10
) -> None:

    for transaction in list_transactions(repository, limit):
        print_transaction(transaction)


def handle_delete(
    repository: TransactionRepository,
    transaction_id: str
) -> None:

    transaction = find_transaction(repository, transaction_id)

    print_transaction(transaction)

    confirm = input("정말 삭제하시겠습니까? (y/N): ")

    if confirm.strip().lower() == "y":
        delete_transaction(repository, transaction_id)
        print("거래 삭제 완료")
    else:
        print("삭제가 취소되었습니다.")


def handle_update(
    repository: TransactionRepository,
    transaction_id: str,
    category_repository: CategoryRepository
) -> None:

    transaction = find_transaction(repository, transaction_id)

    print("변경하지 않을 항목은 Enter를 누르세요.")

    while True:
        try:
            date = input(f"날짜 [{transaction.date}]: ") or transaction.date
            validate_date(date)
            break
        except ValueError as e:
            print(e)

    while True:
        try:
            transaction_type = input(
                f"거래 유형 [{transaction.type}]: "
            ) or transaction.type

            validate_type(transaction_type)
            break
        except ValueError as e:
            print(e)

    categories = list_categories(category_repository)

    if not categories:
        raise ValueError("등록된 카테고리가 없습니다.")

    print("\n[카테고리 선택]")

    for index, category in enumerate(categories, start=1):
        print(f"{index}. {category}")

    while True:
        choice = input(
            f"카테고리 번호 [현재: {transaction.category}] (Enter=유지): "
        )

        if not choice:
            category = transaction.category
            break

        try:
            number = int(choice)

            if number < 1 or number > len(categories):
                print("목록에 있는 번호를 선택하세요.")
                continue

            category = categories[number - 1]
            break

        except ValueError:
            print("카테고리 번호를 숫자로 입력하세요.")

    while True:
        try:
            amount = int(
                input(f"금액 [{transaction.amount}]: ")
                or transaction.amount
            )
            validate_amount(amount)
            break
        except ValueError:
            print("금액은 1 이상의 정수로 입력하세요.")

    memo = input(f"메모 [{transaction.memo}]: ") or transaction.memo

    tags_input = input(
        f"태그 [{', '.join(transaction.tags)}]: "
    )

    if tags_input:
        tags = [
            tag.strip()
            for tag in tags_input.split(",")
            if tag.strip()
        ]
    else:
        tags = transaction.tags

    update_transaction(
        repository=repository,
        category_repository=category_repository,
        transaction_id=transaction_id,
        date=date,
        transaction_type=transaction_type,
        category=category,
        amount=amount,
        memo=memo,
        tags=tags
    )

    print("거래 수정 완료")


def handle_search(
    repository: TransactionRepository,
    from_date: str | None = None,
    to_date: str | None = None,
    category: str | None = None,
    transaction_type: str | None = None,
    q: str | None = None,
    tag: str | None = None
) -> None:

    count = 0

    for transaction in search_transactions(
        repository,
        from_date,
        to_date,
        category,
        transaction_type,
        q,
        tag
    ):

        print_transaction(transaction)
        count += 1

    if count == 0:
        print("검색 조건에 맞는 거래가 없습니다.")
    else:
        print(f"\n검색 결과: 총 {count}건")


# 월별 거래 요약
def handle_summary(
    repository: TransactionRepository,
    month: str,
    budget_repository: BudgetRepository,
    top_n: int = 3
) -> None:

    summary = monthly_summary(repository, month, top_n=top_n)
    budget = get_monthly_budget(budget_repository, month)

    print(f"\n===== {summary['month']} 거래 요약 =====")

    if summary["transaction_count"] == 0:
        print("[데이터 없음] 해당 월에 거래 내역이 없습니다.")

    print(f"총수입: {summary['income']:,}원")
    print(f"총지출: {summary['expense']:,}원")
    print(f"잔액: {summary['balance']:,}원")

    print("\n[월 예산]")

    if budget is None:
        print("설정된 예산이 없습니다.")

    else:
        usage_rate = calculate_budget_usage(
            budget,
            summary["expense"]
        )

        remaining_budget = budget - summary["expense"]

        print(f"설정 예산: {budget:,}원")
        print(f"예산 사용률: {usage_rate:.1f}%")

        if remaining_budget < 0:
            print(f"초과 금액: {-remaining_budget:,}원")
            print("[경고] 설정한 월 예산을 초과했습니다.")
        else:
            print(f"남은 예산: {remaining_budget:,}원")

    print(f"\n[지출 카테고리 TOP {top_n}]")

    if summary["top_expenses"]:
        for rank, (category, amount) in enumerate(
            summary["top_expenses"], start=1
        ):
            print(f"{rank}위. {category}: {amount:,}원")
    elif summary["transaction_count"] > 0:
        print("지출 내역이 없습니다.")
    else:
        print("표시할 지출 카테고리가 없습니다.")


def handle_category_add(
    category_repository: CategoryRepository,
    category: str
) -> None:

    added = add_category(category_repository, category)
    print(f"카테고리 '{added}' 추가 완료")


def handle_category_list(
    category_repository: CategoryRepository
) -> None:

    categories = list_categories(category_repository)

    print("\n[카테고리 목록]")

    if not categories:
        print("등록된 카테고리가 없습니다.")
        return

    for index, category in enumerate(categories, start=1):
        print(f"{index}. {category}")


def handle_category_remove(
    category_repository: CategoryRepository,
    transaction_repository: TransactionRepository,
    category: str
) -> None:

    removed = remove_category(
        category_repository,
        transaction_repository,
        category
    )

    print(f"카테고리 '{removed}' 삭제 완료")


# 예산 등록
def handle_budget_set(
    budget_repository: BudgetRepository,
    month: str,
    amount: int
) -> None:

    set_monthly_budget(budget_repository, month, amount)

    print(f"{month} 예산 {amount:,}원 설정 완료")


# 예산 조회
def handle_budget_show(
    budget_repository: BudgetRepository,
    month: str
) -> None:

    amount = get_monthly_budget(budget_repository, month)

    if amount is None:
        print(f"{month}에 설정된 예산이 없습니다.")
        return

    print(f"{month} 예산: {amount:,}원")


# CSV 내보내기
def handle_export(
    repository: TransactionRepository,
    out_path: str,
    month: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None
) -> None:

    count = export_transactions(
        repository,
        out_path,
        month=month,
        from_date=from_date,
        to_date=to_date
    )

    print(f"[완료] {out_path} ({count} records)")

    if count == 0:
        print("[안내] 조건에 맞는 거래가 없어 헤더만 저장했습니다.")


# CSV 가져오기
def handle_import(
    repository: TransactionRepository,
    category_repository: CategoryRepository,
    from_path: str,
    *,
    strict: bool = False
) -> None:

    if strict:
        print("[가져오기 모드] 엄격 모드")
        print("[안내] 오류 행이 하나라도 있으면 전체 저장을 취소합니다.")
    else:
        print("[가져오기 모드] 기본 모드")
        print("[안내] 오류 행을 제외한 정상 거래만 저장합니다.")

    imported_count, skipped_count, errors = import_transactions(
        repository,
        category_repository,
        from_path,
        strict=strict
    )

    print(
        f"[완료] imported={imported_count}, "
        f"skipped={skipped_count}"
    )

    if errors:
        print("\n[건너뛴 행]")

        for error in errors:
            print(f"- {error}")