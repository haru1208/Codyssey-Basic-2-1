
import calendar
from uuid import uuid4, uuid5, NAMESPACE_URL

from budget_app.models import RecurringRule, Transaction
from budget_app.repository import TransactionRepository
from budget_app.recurring_repository import RecurringRepository
from budget_app.category_repository import CategoryRepository
from budget_app.category_service import list_categories
from budget_app.service import validate_month, validate_type, validate_amount


def add_recurring_rule(
    recurring_repository: RecurringRepository,
    category_repository: CategoryRepository,
    transaction_type: str,
    day: int,
    amount: int,
    category: str,
    memo: str = "",
    tags: list[str] | None = None
) -> RecurringRule:

    validate_type(transaction_type)
    validate_amount(amount)

    if type(day) is not int or not 1 <= day <= 31:
        raise ValueError("반복 날짜는 1~31일 사이로 입력하세요.")

    if category not in list_categories(category_repository):
        raise ValueError(f"등록되지 않은 카테고리입니다: {category}")

    rule = RecurringRule(
        id=str(uuid4()),
        type=transaction_type,
        day=day,
        amount=amount,
        category=category,
        memo=memo,
        tags=tags if tags is not None else []
    )

    recurring_repository.add(rule)
    return rule


def list_recurring_rules(
    recurring_repository: RecurringRepository
) -> list[RecurringRule]:

    return recurring_repository.load_all()


def generate_recurring_transactions(
    recurring_repository: RecurringRepository,
    transaction_repository: TransactionRepository,
    category_repository: CategoryRepository,
    month: str
) -> tuple[int, int]:

    validate_month(month)

    rules = recurring_repository.load_all()
    categories = list_categories(category_repository)

    last_day = calendar.monthrange(
        int(month[:4]),
        int(month[5:7])
    )[1]

    existing_ids = {
        transaction.id
        for transaction in transaction_repository.read_all()
    }

    new_transactions = []
    created_count = 0
    skipped_count = 0
    updated = False

    for rule in rules:

        if rule.category not in categories:
            raise ValueError(
                f"반복 규칙의 카테고리가 등록되어 있지 않습니다: {rule.category}"
            )

        if month in rule.generated_months:
            skipped_count += 1
            continue

        day = min(rule.day, last_day)
        transaction_id = str(
            uuid5(NAMESPACE_URL, f"budget-app:{rule.id}:{month}")
        )

        if transaction_id in existing_ids:
            skipped_count += 1
        else:
            transaction = Transaction(
                id=transaction_id,
                type=rule.type,
                date=f"{month}-{day:02d}",
                amount=rule.amount,
                category=rule.category,
                memo=rule.memo,
                tags=rule.tags.copy()
            )

            new_transactions.append(transaction)
            existing_ids.add(transaction_id)
            created_count += 1

        rule.generated_months.append(month)
        updated = True

    if new_transactions:
        transaction_repository.add_many(new_transactions)

    if updated:
        recurring_repository.save_all(rules)

    return created_count, skipped_count
