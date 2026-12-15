
from budget_app.recurring_repository import RecurringRepository
from budget_app.recurring_service import (
    add_recurring_rule,
    list_recurring_rules,
    generate_recurring_transactions
)
from budget_app.repository import TransactionRepository
from budget_app.category_repository import CategoryRepository
from budget_app.category_service import list_categories


def handle_recurring_add(
    recurring_repository: RecurringRepository,
    category_repository: CategoryRepository
) -> None:

    transaction_type = input("거래 유형(income/expense): ").strip()

    day = int(input("매월 반복 날짜(1~31): "))
    amount = int(input("금액: "))

    categories = list_categories(category_repository)

    if not categories:
        raise ValueError("등록된 카테고리가 없습니다.")

    print("\n[카테고리 목록]")

    for index, category in enumerate(categories, start=1):
        print(f"{index}. {category}")

    choice = int(input("카테고리 번호: "))

    if not 1 <= choice <= len(categories):
        raise ValueError("올바른 카테고리 번호를 선택하세요.")

    category = categories[choice - 1]
    memo = input("메모: ")
    tags_input = input("태그(쉼표로 구분): ")

    tags = [
        tag.strip()
        for tag in tags_input.split(",")
        if tag.strip()
    ]

    rule = add_recurring_rule(
        recurring_repository,
        category_repository,
        transaction_type,
        day,
        amount,
        category,
        memo,
        tags
    )

    print(f"\n[등록 완료] 반복 규칙 ID: {rule.id}")


def handle_recurring_list(
    recurring_repository: RecurringRepository
) -> None:

    rules = list_recurring_rules(recurring_repository)

    if not rules:
        print("등록된 반복 내역이 없습니다.")
        return

    print("\n[반복 내역 목록]")

    for rule in rules:
        print("-" * 40)
        print(f"ID: {rule.id}")
        print(f"유형: {rule.type}")
        print(f"반복 날짜: 매월 {rule.day}일")
        print(f"카테고리: {rule.category}")
        print(f"금액: {rule.amount:,}원")
        print(f"메모: {rule.memo}")
        print(f"태그: {', '.join(rule.tags)}")


def handle_recurring_generate(
    recurring_repository: RecurringRepository,
    transaction_repository: TransactionRepository,
    category_repository: CategoryRepository,
    month: str
) -> None:

    created, skipped = generate_recurring_transactions(
        recurring_repository,
        transaction_repository,
        category_repository,
        month
    )

    print(f"\n[{month} 반복 거래 생성 완료]")
    print(f"생성: {created}건")
    print(f"건너뜀: {skipped}건")
